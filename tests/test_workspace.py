import errno
import fcntl
import os
import tempfile
import unittest
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from threading import Event
from unittest.mock import patch

from boughshift.demo import create_demo
from boughshift.filesystem import WorkspaceError, read_json, walk_tree, write_json
from boughshift.workspace import StaleTrialError, Store


class WorkspaceTests(unittest.TestCase):
    def setUp(self):
        temporary = tempfile.TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        root = Path(temporary.name)
        self.store = Store(root / "data")
        self.main = root / "project"
        self.main.mkdir()
        self.write(self.main, "project.txt", "stable\n")
        self.write(self.main, "theme.txt", "light\n")
        self.write(self.main, "route.txt", "08:00\n")
        self.write(self.main, "obsolete.txt", "old\n")
        self.project = self.store.register(self.main)
        self.branch_id = self.store.create_branch(self.project, "Evening")
        self.branch = self.store.branch_path(self.project, self.branch_id)

    @staticmethod
    def write(root, path, value):
        target = root / path
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(value, encoding="utf-8")

    def review(self):
        return {item.path: item for item in self.store.review(self.project, self.branch_id)}

    def prepare(self, *files):
        return self.store.prepare(self.project, self.branch_id, files)

    def apply(self):
        return self.store.apply(self.project, self.branch_id)

    def test_trial_rehearses_selected_changes_on_top_of_current_main(self):
        self.write(self.main, "project.txt", "stable with hotfix\n")
        self.write(self.main, "route.txt", "09:00\n")
        self.write(self.branch, "route.txt", "10:00\n")
        self.write(self.branch, "theme.txt", "dark\n")
        self.write(self.branch, "assets/palette.txt", "mint\n")
        (self.branch / "obsolete.txt").unlink()

        self.assertEqual({name: entry.status for name, entry in self.review().items()}, {
            "assets/palette.txt": "Added", "obsolete.txt": "Deleted",
            "route.txt": "Conflict", "theme.txt": "Modified",
        })
        self.assertIn("+dark", self.store.diff(self.project, self.branch_id, "theme.txt"))
        with self.assertRaisesRegex(WorkspaceError, "conflicts"):
            self.prepare("route.txt")
        trial = self.prepare("theme.txt", "obsolete.txt")
        self.assertEqual((trial / "theme.txt").read_text(), "dark\n")
        self.assertEqual((trial / "project.txt").read_text(), "stable with hotfix\n")
        self.assertEqual((trial / "route.txt").read_text(), "09:00\n")
        self.assertFalse((trial / "obsolete.txt").exists())
        self.assertFalse((trial / "assets/palette.txt").exists())
        self.assertTrue((self.main / "obsolete.txt").exists())
        self.assertEqual((self.main / "theme.txt").read_text(), "light\n")

        self.write(trial, "output/render.txt", "temporary output\n")
        self.assertEqual(self.apply(), 2)
        self.assertEqual((self.main / "theme.txt").read_text(), "dark\n")
        self.assertEqual((self.main / "route.txt").read_text(), "09:00\n")
        self.assertFalse((self.main / "output").exists())
        self.assertFalse((self.main / "obsolete.txt").exists())
        self.assertEqual(self.store.undo(self.project), 2)
        self.assertEqual((self.main / "theme.txt").read_text(), "light\n")
        self.assertEqual((self.main / "obsolete.txt").read_text(), "old\n")
        self.assertEqual((self.main / "project.txt").read_text(), "stable with hotfix\n")
        branch = self.store.list_projects()[self.project]["branches"][self.branch_id]
        self.assertFalse(branch["trial"]["applied"])

    def test_binary_addition_and_permission_change_are_reversible(self):
        (self.branch / "new").mkdir()
        (self.branch / "new" / "pixels.bin").write_bytes(b"\x00\x01\xff")
        (self.branch / "theme.txt").chmod(0o755)
        original_mode = (self.main / "theme.txt").stat().st_mode & 0o777
        self.prepare("new/pixels.bin", "theme.txt")
        self.apply()
        self.assertEqual((self.main / "new/pixels.bin").read_bytes(), b"\x00\x01\xff")
        self.assertEqual((self.main / "theme.txt").stat().st_mode & 0o777, 0o755)
        self.store.undo(self.project)
        self.assertFalse((self.main / "new").exists())
        self.assertEqual((self.main / "theme.txt").stat().st_mode & 0o777, original_mode)

    def test_changed_main_requires_fresh_trial(self):
        self.write(self.branch, "theme.txt", "dark\n")
        self.prepare("theme.txt")
        self.write(self.main, "project.txt", "edited after trial\n")
        with self.assertRaisesRegex(WorkspaceError, "Main changed"):
            self.apply()
        self.assertEqual((self.main / "theme.txt").read_text(), "light\n")
        self.store.discard_trial(self.project, self.branch_id)
        self.prepare("theme.txt")
        self.assertEqual(self.apply(), 1)

    def test_trial_and_branch_edits_invalidate_preparation(self):
        self.write(self.branch, "theme.txt", "dark\n")
        trial = self.prepare("theme.txt")
        self.write(trial, "project.txt", "edited in trial\n")
        with self.assertRaisesRegex(WorkspaceError, "edited in the trial"):
            self.apply()
        self.write(trial, "project.txt", "stable\n")
        self.write(self.branch, "theme.txt", "darker\n")
        with self.assertRaisesRegex(WorkspaceError, "branch changed"):
            self.apply()
        self.assertEqual((self.main / "theme.txt").read_text(), "light\n")

    def test_selection_rejects_file_directory_collision(self):
        (self.branch / "theme.txt").unlink()
        self.write(self.branch, "theme.txt/folder-file.txt", "inside\n")
        collision = self.review()["theme.txt"]
        self.assertEqual(collision.status, "Conflict")
        self.assertFalse(collision.acknowledgeable)
        with self.assertRaisesRegex(WorkspaceError, "conflicts"):
            self.prepare("theme.txt")
        with self.assertRaisesRegex(WorkspaceError, "acknowledgement"):
            self.store.prepare(self.project, self.branch_id, ["theme.txt"],
                               acknowledged_conflicts=[collision])
        self.assertEqual((self.main / "theme.txt").read_text(), "light\n")

    def test_conflict_acknowledgement_preserves_branch_baselines_through_apply_and_undo(self):
        second = self.store.create_branch(self.project, "Morning")
        self.write(self.store.branch_path(self.project, second), "theme.txt", "morning\n")
        self.write(self.main, "theme.txt", "high contrast\n")
        self.write(self.main, "project.txt", "stable with hotfix\n")
        self.write(self.branch, "theme.txt", "dark\n")
        self.write(self.branch, "project.txt", "unselected branch edit\n")

        conflict = self.review()["theme.txt"]
        second_before = self.store.list_projects()[self.project]["branches"][second]
        self.assertFalse(conflict.selectable)
        self.assertTrue(conflict.acknowledgeable)
        with self.assertRaisesRegex(WorkspaceError, "conflicts"):
            self.prepare("theme.txt")
        trial = self.store.prepare(self.project, self.branch_id, ["theme.txt"],
                                   acknowledged_conflicts=[conflict])
        self.assertEqual((trial / "theme.txt").read_text(), "dark\n")
        self.assertEqual((trial / "project.txt").read_text(), "stable with hotfix\n")
        self.assertEqual((self.main / "theme.txt").read_text(), "high contrast\n")
        self.assertEqual(self.review()["theme.txt"], conflict)

        self.assertEqual(self.apply(), 1)
        self.assertEqual((self.main / "theme.txt").read_text(), "dark\n")
        self.assertEqual((self.main / "project.txt").read_text(), "stable with hotfix\n")
        self.store.discard_trial(self.project, self.branch_id)
        self.write(self.branch, "theme.txt", "darker\n")

        restarted = Store(self.store.root)
        self.assertEqual({change.path: change.status for change in restarted.review(self.project, self.branch_id)},
                         {"project.txt": "Conflict", "theme.txt": "Modified"})
        self.assertEqual([change.status for change in restarted.review(self.project, second)], ["Conflict"])
        self.assertEqual(restarted.list_projects()[self.project]["branches"][second], second_before)
        self.assertEqual(restarted.undo(self.project), 1)
        self.assertEqual((self.main / "theme.txt").read_text(), "high contrast\n")
        self.assertEqual((self.branch / "theme.txt").read_text(), "darker\n")
        self.assertEqual(self.review()["theme.txt"].status, "Conflict")
        self.assertEqual([change.status for change in restarted.review(self.project, second)], ["Conflict"])
        self.assertEqual(restarted.list_projects()[self.project]["branches"][second], second_before)

    def test_conflict_acknowledgement_requires_selected_path_and_fresh_review(self):
        self.write(self.main, "theme.txt", "high contrast\n")
        self.write(self.branch, "theme.txt", "dark\n")
        self.write(self.branch, "route.txt", "10:00\n")
        catalog_before = self.store.catalog.read_bytes()
        conflict = self.review()["theme.txt"]
        with self.assertRaisesRegex(WorkspaceError, "acknowledgement"):
            self.store.prepare(self.project, self.branch_id, ["route.txt"],
                               acknowledged_conflicts=[conflict])
        for root in (self.main, self.branch):
            with self.subTest(root=root.name):
                conflict = self.review()["theme.txt"]
                self.write(root, "theme.txt", "edited after review\n" + root.name)
                with self.assertRaisesRegex(WorkspaceError, "acknowledgement"):
                    self.store.prepare(self.project, self.branch_id, ["theme.txt"],
                                       acknowledged_conflicts=[conflict])
        self.assertEqual(self.store.catalog.read_bytes(), catalog_before)

    def test_conflict_acknowledgement_allows_a_reviewed_deletion(self):
        self.write(self.main, "obsolete.txt", "new Main content\n")
        (self.branch / "obsolete.txt").unlink()
        conflict = self.review()["obsolete.txt"]
        trial = self.store.prepare(self.project, self.branch_id, ["obsolete.txt"],
                                   acknowledged_conflicts=[conflict])
        self.assertFalse((trial / "obsolete.txt").exists())
        self.assertEqual(self.apply(), 1)
        self.assertFalse((self.main / "obsolete.txt").exists())
        self.assertEqual(self.store.undo(self.project), 1)
        self.assertEqual((self.main / "obsolete.txt").read_text(), "new Main content\n")

    def assert_stale_deletion_preserves_state(self):
        main_before = walk_tree(self.main)
        catalog_before = self.store.catalog.read_bytes()
        base = self.branch.parent / "base.json"
        base_before = base.read_bytes()
        with patch.object(self.store, "_integrate", wraps=self.store._integrate) as integrate:
            with self.assertRaisesRegex(StaleTrialError, r"obsolete\.txt"):
                self.apply()
            integrate.assert_not_called()
        self.assertEqual(walk_tree(self.main), main_before)
        self.assertEqual(self.store.catalog.read_bytes(), catalog_before)
        self.assertIsNone(self.store.list_projects()[self.project]["pending"])
        self.assertEqual(base.read_bytes(), base_before)

    def test_selected_deletion_rejects_directory_in_branch_after_prepare(self):
        (self.branch / "obsolete.txt").unlink()
        self.prepare("obsolete.txt")
        (self.branch / "obsolete.txt").mkdir()
        self.assert_stale_deletion_preserves_state()

    def test_selected_deletion_rejects_directory_in_trial_after_prepare(self):
        (self.branch / "obsolete.txt").unlink()
        trial = self.prepare("obsolete.txt")
        self.write(trial, "obsolete.txt/render.txt", "temporary output\n")
        self.assert_stale_deletion_preserves_state()

    def test_undo_preserves_later_edits(self):
        self.write(self.branch, "theme.txt", "dark\n")
        self.prepare("theme.txt")
        self.apply()
        self.write(self.main, "theme.txt", "manual edit\n")
        with self.assertRaisesRegex(WorkspaceError, "newer changes"):
            self.store.undo(self.project)
        self.assertEqual((self.main / "theme.txt").read_text(), "manual edit\n")

    def test_interrupted_integration_recovers_prior_files(self):
        self.write(self.branch, "project.txt", "branch project\n")
        self.write(self.branch, "theme.txt", "dark\n")
        self.prepare("project.txt", "theme.txt")
        original = self.store._write_change

        def interrupted(root, path, *args):
            if path == "theme.txt":
                raise KeyboardInterrupt
            return original(root, path, *args)

        with patch.object(self.store, "_write_change", side_effect=interrupted):
            with self.assertRaises(KeyboardInterrupt):
                self.apply()
        self.assertEqual((self.main / "project.txt").read_text(), "branch project\n")

        restarted = Store(self.store.root)
        self.assertTrue(restarted.list_projects()[self.project]["pending"])
        restarted.recover(self.project)
        self.assertEqual((self.main / "project.txt").read_text(), "stable\n")
        self.assertEqual((self.main / "theme.txt").read_text(), "light\n")
        self.assertIsNone(restarted.list_projects()[self.project]["pending"])
        self.assertEqual(restarted.apply(self.project, self.branch_id), 2)

    def test_io_failure_rolls_back_without_losing_trial(self):
        self.write(self.branch, "project.txt", "branch project\n")
        self.write(self.branch, "theme.txt", "dark\n")
        self.prepare("project.txt", "theme.txt")
        original = self.store._write_change

        def failed(root, path, *args):
            if path == "theme.txt":
                raise OSError("simulated disk error")
            return original(root, path, *args)

        with patch.object(self.store, "_write_change", side_effect=failed):
            with self.assertRaisesRegex(WorkspaceError, "rolled back"):
                self.apply()
        self.assertEqual((self.main / "project.txt").read_text(), "stable\n")
        self.assertIsNone(self.store.list_projects()[self.project]["pending"])
        self.assertEqual(self.apply(), 2)

    def test_pending_catalog_write_failure_discards_unreferenced_journal(self):
        self.write(self.branch, "theme.txt", "dark\n")
        self.prepare("theme.txt")
        directory = self.store.data / self.project
        original_entries = set(directory.iterdir())
        with patch.object(self.store, "_save", side_effect=OSError(errno.ENOSPC, "disk full")):
            with self.assertRaises(OSError) as raised:
                self.apply()
        self.assertEqual(raised.exception.errno, errno.ENOSPC)
        self.assertEqual(set(directory.iterdir()), original_entries)
        self.assertEqual((self.main / "theme.txt").read_text(), "light\n")
        self.assertIsNone(self.store.list_projects()[self.project]["pending"])
        self.assertEqual(self.apply(), 1)

    def test_pending_catalog_sync_failure_keeps_referenced_journal(self):
        self.write(self.branch, "theme.txt", "dark\n")
        self.prepare("theme.txt")
        save = self.store._save

        def fail_after_replacement(catalog):
            save(catalog)
            raise OSError(errno.EIO, "catalog directory sync failed")

        with patch.object(self.store, "_save", side_effect=fail_after_replacement):
            with self.assertRaises(OSError):
                self.apply()
        restarted = Store(self.store.root)
        pending = restarted.list_projects()[self.project]["pending"]
        self.assertTrue(pending)
        self.assertTrue((restarted.data / self.project / pending / "journal.json").is_file())
        self.assertEqual((self.main / "theme.txt").read_text(), "light\n")
        restarted.recover(self.project)
        self.assertIsNone(restarted.list_projects()[self.project]["pending"])
        self.assertEqual(restarted.apply(self.project, self.branch_id), 1)

    def test_process_exit_at_apply_boundaries_recovers_from_catalog(self):
        self.write(self.branch, "assets/added.txt", "new\n")
        self.write(self.branch, "theme.txt", "dark\n")
        self.prepare("assets/added.txt", "theme.txt")
        before = walk_tree(self.main)
        catalog_before = self.store.catalog.read_bytes()
        for boundary in ("pending catalog", "last Main write", "committed catalog"):
            with self.subTest(boundary=boundary):
                child = os.fork()
                if child == 0:
                    save = self.store._save
                    write_change = self.store._write_change

                    def save_and_exit(catalog):
                        save(catalog)
                        pending = catalog["projects"][self.project]["pending"]
                        if boundary == ("pending catalog" if pending else "committed catalog"):
                            os._exit(23)

                    def write_and_exit(root, path, *args):
                        write_change(root, path, *args)
                        if boundary == "last Main write" and path == "theme.txt":
                            os._exit(23)

                    self.store._save = save_and_exit
                    self.store._write_change = write_and_exit
                    try:
                        self.apply()
                    finally:
                        os._exit(1)

                self.assertEqual(os.waitstatus_to_exitcode(os.waitpid(child, 0)[1]), 23)
                restarted = Store(self.store.root)
                state = restarted.list_projects()[self.project]
                if boundary == "committed catalog":
                    self.assertIsNone(state["pending"])
                    self.assertTrue(state["branches"][self.branch_id]["trial"]["applied"])
                    restarted.recover(self.project)
                    self.assertEqual((self.main / "theme.txt").read_text(), "dark\n")
                    self.assertEqual(restarted.undo(self.project), 2)
                else:
                    self.assertTrue(state["pending"])
                    restarted.recover(self.project)
                    self.assertEqual(self.store.catalog.read_bytes(), catalog_before)
                self.assertEqual(walk_tree(self.main), before)

    def assert_concurrent_apply_waits_for_main(self, second, lock_path):
        second_project = second.register(self.main)
        second_branch = second.create_branch(second_project, "Morning")
        self.write(second.branch_path(second_project, second_branch), "theme.txt", "contrast\n")
        second.prepare(second_project, second_branch, ["theme.txt"])
        self.write(self.branch, "theme.txt", "dark\n")
        self.prepare("theme.txt")
        expected_lock = lock_path.stat()
        first_writing, resume_first = Event(), Event()
        second_progress, second_lock_attempt = Event(), Event()
        write_change = self.store._write_change
        flock = fcntl.flock
        second_main = second._main

        def hold_first(*args):
            first_writing.set()
            if not resume_first.wait(10):
                raise TimeoutError("The first Apply was not released")
            return write_change(*args)

        def observe_lock(descriptor, operation):
            fd = descriptor if isinstance(descriptor, int) else descriptor.fileno()
            if first_writing.is_set() and os.path.samestat(os.fstat(fd), expected_lock):
                try:
                    flock(fd, operation | fcntl.LOCK_NB)
                except BlockingIOError:
                    second_lock_attempt.set()
                finally:
                    second_progress.set()
            return flock(descriptor, operation)

        def observe_second_read(root):
            second_progress.set()
            return second_main(root)

        with (patch.object(self.store, "_write_change", side_effect=hold_first),
              patch.object(second, "_main", side_effect=observe_second_read),
              patch.object(fcntl, "flock", side_effect=observe_lock),
              ThreadPoolExecutor(max_workers=2) as workers):
            first_result = workers.submit(self.apply)
            try:
                self.assertTrue(first_writing.wait(5))
                second_result = workers.submit(second.apply, second_project, second_branch)
                if not second_progress.wait(5) and second_result.done():
                    second_result.result()
                self.assertTrue(second_progress.is_set())
                self.assertTrue(second_lock_attempt.is_set(), "The second Apply read Main without waiting")
            finally:
                resume_first.set()
            self.assertEqual(first_result.result(timeout=5), 1)
            with self.assertRaises(StaleTrialError):
                second_result.result(timeout=5)
        self.assertEqual((self.main / "theme.txt").read_text(), "dark\n")
        self.assertIsNone(second.list_projects()[second_project]["pending"])

    def test_concurrent_apply_clients_of_one_store_wait_for_catalog_lock(self):
        second = Store(self.store.root)
        self.assert_concurrent_apply_waits_for_main(second, self.store.root / "lock")

    def test_concurrent_apply_from_separate_stores_waits_for_main_lock(self):
        second = Store(self.main.parent / "second-store")
        self.assert_concurrent_apply_waits_for_main(second, self.main)

    def test_external_edit_during_apply_is_preserved_by_recovery(self):
        self.write(self.branch, "project.txt", "branch project\n")
        self.write(self.branch, "theme.txt", "dark\n")
        self.prepare("project.txt", "theme.txt")
        write_change = self.store._write_change

        def edit_before_second_write(root, path, *args):
            if path == "theme.txt":
                self.write(self.main, "theme.txt", "external edit\n")
            return write_change(root, path, *args)

        with patch.object(self.store, "_write_change", side_effect=edit_before_second_write):
            with self.assertRaisesRegex(WorkspaceError, "Recovery required"):
                self.apply()
        restarted = Store(self.store.root)
        self.assertTrue(restarted.list_projects()[self.project]["pending"])
        with self.assertRaisesRegex(WorkspaceError, "overwrite an external edit"):
            restarted.recover(self.project)
        self.assertEqual((self.main / "theme.txt").read_text(), "external edit\n")
        self.assertEqual((self.main / "project.txt").read_text(), "branch project\n")

    def test_recovery_refuses_to_overwrite_external_edit(self):
        self.write(self.branch, "project.txt", "branch project\n")
        self.write(self.branch, "theme.txt", "dark\n")
        self.prepare("project.txt", "theme.txt")
        with patch.object(self.store, "_write_change", side_effect=KeyboardInterrupt):
            with self.assertRaises(KeyboardInterrupt):
                self.apply()
        self.write(self.main, "theme.txt", "external edit\n")
        with self.assertRaisesRegex(WorkspaceError, "overwrite an external edit"):
            self.store.recover(self.project)
        self.assertEqual((self.main / "theme.txt").read_text(), "external edit\n")

    def test_branch_can_keep_editing_an_applied_file(self):
        self.write(self.branch, "theme.txt", "dark\n")
        (self.branch / "obsolete.txt").unlink()
        self.prepare("theme.txt", "obsolete.txt")
        self.apply()
        self.store.discard_trial(self.project, self.branch_id)
        self.assertEqual(self.review(), {})

        self.write(self.branch, "theme.txt", "darker\n")
        self.write(self.branch, "obsolete.txt", "returned\n")
        self.assertEqual({name: entry.status for name, entry in self.review().items()},
                         {"obsolete.txt": "Added", "theme.txt": "Modified"})
        self.prepare("theme.txt")
        self.apply()
        self.assertEqual((self.main / "theme.txt").read_text(), "darker\n")
        self.store.undo(self.project)
        self.assertEqual((self.main / "theme.txt").read_text(), "dark\n")
        self.assertEqual(self.review()["theme.txt"].status, "Modified")

        self.write(self.main, "theme.txt", "edited in main\n")
        self.assertEqual(self.review()["theme.txt"].status, "Conflict")

    def test_undo_restores_the_review_of_the_source_branch(self):
        self.write(self.branch, "theme.txt", "dark\n")
        self.prepare("theme.txt")
        self.apply()
        self.store.undo(self.project)
        self.assertEqual({name: entry.status for name, entry in self.review().items()},
                         {"theme.txt": "Modified"})
        restarted = Store(self.store.root)
        self.assertEqual(restarted.apply(self.project, self.branch_id), 1)

    def test_undo_accepts_an_integration_without_a_recorded_branch(self):
        self.write(self.branch, "theme.txt", "dark\n")
        self.prepare("theme.txt")
        self.apply()
        last = self.store.list_projects()[self.project]["last"]
        path = self.store.data / self.project / last / "journal.json"
        journal = read_json(path)
        del journal["branch_id"], journal["base"]
        write_json(path, journal)
        self.assertEqual(self.store.undo(self.project), 1)
        self.assertEqual((self.main / "theme.txt").read_text(), "light\n")

    def test_recovery_after_a_kill_removes_partial_copies(self):
        self.write(self.branch, "assets/deep/palette.txt", "mint\n")
        self.write(self.branch, "theme.txt", "dark\n")
        self.prepare("assets/deep/palette.txt", "theme.txt")
        # A child process dies in the middle of the second write, without Python cleanup.
        child = os.fork()
        if child == 0:
            replace = os.replace

            def killed(source, target):
                if Path(target) == self.main / "theme.txt":
                    os._exit(9)
                replace(source, target)

            os.replace = killed
            try:
                self.apply()
            finally:
                os._exit(1)
        self.assertEqual(os.waitstatus_to_exitcode(os.waitpid(child, 0)[1]), 9)
        self.assertTrue(list(self.main.glob(".boughshift-*")))
        self.write(self.main, ".boughshift-notes", "unrelated\n")

        restarted = Store(self.store.root)
        restarted.recover(self.project)
        self.assertEqual([path.name for path in self.main.glob(".boughshift-*")], [".boughshift-notes"])
        self.assertFalse((self.main / "assets").exists())
        self.assertEqual((self.main / "theme.txt").read_text(), "light\n")

    def test_long_folder_name_can_be_registered(self):
        folder = self.main.parent / ("n" * 150)
        folder.mkdir()
        project = self.store.register(folder)
        self.assertEqual(self.store.list_projects()[project]["name"], "n" * 100)

    def test_vcs_metadata_excluded_and_symbolic_links_rejected(self):
        self.write(self.main, ".git/info", "repository metadata\n")
        branch_id = self.store.create_branch(self.project, "Second")
        self.assertFalse((self.store.branch_path(self.project, branch_id) / ".git").exists())
        (self.branch / "pointer").symlink_to(self.main / "theme.txt")
        with self.assertRaisesRegex(WorkspaceError, "Unsupported item"):
            self.review()

    def test_demo_combines_a_visual_change_with_an_independent_edit(self):
        project, branch = create_demo(self.store)
        sample = Path(self.store.list_projects()[project]["path"])
        trial = self.store.prepare(project, branch, ["style.css"])
        self.assertIn("North Ridge field guide", (trial / "index.html").read_text())
        self.assertIn("#24332e", (trial / "style.css").read_text())
        self.assertIn("#eaece6", (sample / "style.css").read_text())
        self.assertFalse((trial / "palette.txt").exists())


if __name__ == "__main__":
    unittest.main()
