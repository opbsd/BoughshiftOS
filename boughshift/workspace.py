"""Projects, three-way reviews, trial workspaces and reversible integration."""

import difflib
import errno
import fcntl
import os
import shutil
import uuid
from contextlib import contextmanager
from dataclasses import dataclass
from pathlib import Path, PurePosixPath

from .filesystem import (
    WorkspaceError,
    checked_path,
    copy_file,
    copy_tree,
    fingerprint,
    read_json,
    regular_file,
    sync_directory,
    walk_tree,
    write_json,
)


class StaleTrialError(WorkspaceError):
    """The prepared trial no longer matches the files reviewed for it."""


@dataclass(frozen=True)
class Change:
    path: str
    status: str
    current: str | None
    branch: str | None
    acknowledgeable: bool = False

    @property
    def selectable(self):
        return self.status != "Conflict"


def review_changes(base, current, branch):
    changes = []
    for path in sorted(base.keys() | branch.files.keys()):
        original, main_file, branch_file = base.get(path), current.files.get(path), branch.files.get(path)
        if original == branch_file or main_file == branch_file:
            continue
        blocked = path in current.directories or path in branch.directories or any(
            parent.as_posix() in current.files or parent.as_posix() in branch.files
            for parent in PurePosixPath(path).parents
        )
        if blocked or main_file != original:
            status = "Conflict"
        elif branch_file is None:
            status = "Deleted"
        elif original is None:
            status = "Added"
        else:
            status = "Modified"
        changes.append(Change(path, status, main_file, branch_file,
                              acknowledgeable=status == "Conflict" and not blocked))
    return changes


def _identifier():
    return uuid.uuid4().hex


def _label(value):
    value = value.strip()
    if not value or len(value) > 100 or any(ord(character) < 32 for character in value):
        raise WorkspaceError("Enter a name between 1 and 100 characters.")
    return value


class Store:
    def __init__(self, root):
        self.root = Path(root).expanduser().resolve()
        self.root.mkdir(parents=True, exist_ok=True, mode=0o700)
        self.catalog = self.root / "catalog.json"
        self.data = self.root / "workspaces"
        self.data.mkdir(exist_ok=True, mode=0o700)

    @classmethod
    def default(cls):
        state = os.environ.get("XDG_DATA_HOME") or Path.home() / ".local" / "share"
        return cls(Path(state) / "boughshift")

    @contextmanager
    def _locked(self):
        with (self.root / "lock").open("a+b") as lock:
            fcntl.flock(lock, fcntl.LOCK_EX)
            yield read_json(self.catalog) if self.catalog.exists() else {"projects": {}}

    def _save(self, catalog):
        write_json(self.catalog, catalog)

    @contextmanager
    def _main_write_lock(self, project_id):
        with self._locked() as catalog:
            project, root, directory = self._project(catalog, project_id)
            try:
                descriptor = os.open(root, os.O_RDONLY | os.O_DIRECTORY | os.O_NOFOLLOW)
            except OSError as error:
                raise WorkspaceError(f"Workspace folder is unavailable: {root}") from error
            try:
                fcntl.flock(descriptor, fcntl.LOCK_EX)
                if not os.path.samestat(os.fstat(descriptor), root.lstat()):
                    raise WorkspaceError(f"The project folder changed while waiting for access: {root}")
                yield catalog, project, root, directory
            finally:
                os.close(descriptor)

    def list_projects(self):
        with self._locked() as catalog:
            return catalog["projects"]

    def register(self, path, name=None):
        root = Path(path).expanduser().resolve(strict=True)
        if not root.is_dir():
            raise WorkspaceError("Choose a folder to register as a project.")
        inside_store = root.is_relative_to(self.root) and not root.is_relative_to(self.root / "samples")
        if inside_store or self.root.is_relative_to(root):
            raise WorkspaceError("Choose a project folder outside managed workspace storage.")
        with self._locked() as catalog:
            for project_id, project in catalog["projects"].items():
                if Path(project["path"]) == root:
                    return project_id
            project_id = _identifier()
            catalog["projects"][project_id] = {
                "name": _label(name or root.name[:100]),
                "path": str(root),
                "branches": {},
                "pending": None,
                "last": None,
            }
            (self.data / project_id).mkdir(mode=0o700)
            sync_directory(self.data)
            self._save(catalog)
            return project_id

    def _project(self, catalog, project_id):
        try:
            project = catalog["projects"][project_id]
        except KeyError as error:
            raise WorkspaceError("Project is unavailable.") from error
        return project, Path(project["path"]), self.data / project_id

    @staticmethod
    def _branch(project, directory, branch_id):
        try:
            return project["branches"][branch_id], directory / branch_id
        except KeyError as error:
            raise WorkspaceError("Branch is unavailable.") from error

    @staticmethod
    def _ready(project):
        if project["pending"]:
            raise WorkspaceError("An interrupted integration needs recovery first.")

    @staticmethod
    def _main(root):
        if root.resolve() != root:
            raise WorkspaceError(f"The project folder now points elsewhere: {root}")
        return walk_tree(root)

    def branch_path(self, project_id, branch_id):
        return self.data / project_id / branch_id / "files"

    def create_branch(self, project_id, name):
        name = _label(name)
        with self._locked() as catalog:
            project, root, directory = self._project(catalog, project_id)
            self._ready(project)
            if any(branch["name"].casefold() == name.casefold()
                   for branch in project["branches"].values()):
                raise WorkspaceError("A branch with this name already exists.")
            branch_id = _identifier()
            location = directory / branch_id
            location.mkdir(mode=0o700)
            try:
                initial = self._main(root)
                copy_tree(root, location / "files", initial)
                write_json(location / "base.json", initial.files)
            except BaseException:
                shutil.rmtree(location, ignore_errors=True)
                raise
            project["branches"][branch_id] = {"name": name, "trial": None}
            self._save(catalog)
            return branch_id

    @staticmethod
    def _base(branch, location):
        """Return the branch snapshot updated with the files it has already applied."""
        base = read_json(location / "base.json") | branch.get("applied_base", {})
        return {path: value for path, value in base.items() if value is not None}

    def _review(self, root, branch, location):
        current = self._main(root)
        files = walk_tree(location / "files")
        return current, review_changes(self._base(branch, location), current, files)

    def review(self, project_id, branch_id):
        with self._locked() as catalog:
            project, root, directory = self._project(catalog, project_id)
            self._ready(project)
            branch, location = self._branch(project, directory, branch_id)
            _, changes = self._review(root, branch, location)
            return changes

    def diff(self, project_id, branch_id, relative):
        def read(root):
            path = checked_path(root, relative)
            if not path.is_file():
                return []
            with regular_file(path) as (stream, _):
                data = stream.read(128 * 1024 + 1)
            if b"\0" in data or len(data) > 128 * 1024:
                return None
            try:
                return data.decode("utf-8").splitlines()
            except UnicodeDecodeError:
                return None

        with self._locked() as catalog:
            project, root, directory = self._project(catalog, project_id)
            _, location = self._branch(project, directory, branch_id)
            if root.resolve() != root:
                raise WorkspaceError("The project folder now points elsewhere.")
            main, branch = read(root), read(location / "files")
        if main is None or branch is None:
            return "Binary or large file. Open the project or branch folder to inspect it."
        lines = difflib.unified_diff(main, branch, "Main", "Branch", lineterm="")
        return "\n".join(lines) or "No text difference. Review file status or permissions."

    def trial_path(self, project_id, branch_id, trial_id):
        return self.data / project_id / branch_id / trial_id / "preview"

    def prepare(self, project_id, branch_id, selected, *, acknowledged_conflicts=()):
        """Prepare selected paths, with explicit acknowledgement of reviewed conflicts."""
        selected = set(selected)
        if not selected:
            raise WorkspaceError("Select at least one file to include in the trial.")
        with self._locked() as catalog:
            project, root, directory = self._project(catalog, project_id)
            self._ready(project)
            branch, location = self._branch(project, directory, branch_id)
            if branch["trial"]:
                raise WorkspaceError("Discard the existing trial before preparing a new one.")
            current, changes = self._review(root, branch, location)
            reviewed = {change.path: change for change in changes}
            eligible = {path for path, change in reviewed.items() if change.selectable}
            for change in acknowledged_conflicts:
                if (change.path not in selected or not change.acknowledgeable
                        or reviewed.get(change.path) != change):
                    raise WorkspaceError("Conflict acknowledgement is no longer valid. Refresh the review.")
                eligible.add(change.path)
            if selected - eligible:
                raise WorkspaceError("The selection has changed or contains conflicts. Refresh the review.")
            plan = {path: {"before": reviewed[path].current, "after": reviewed[path].branch}
                    for path in sorted(selected)}
            trial_id = _identifier()
            trial = location / trial_id
            trial.mkdir(mode=0o700)
            try:
                copy_tree(root, trial / "preview", current)
                (trial / "payload").mkdir()
                for path, change in plan.items():
                    preview_file = checked_path(trial / "preview", path)
                    if change["after"] is None:
                        preview_file.unlink()
                    else:
                        copy_file(checked_path(location / "files", path), trial / "payload" / path,
                                  change["after"])
                        copy_file(trial / "payload" / path, preview_file, change["after"])
                write_json(trial / "plan.json", {
                    "changes": plan, "main": current.files, "directories": sorted(current.directories)
                })
            except BaseException:
                shutil.rmtree(trial, ignore_errors=True)
                raise
            branch["trial"] = {"id": trial_id, "applied": False, "paths": list(plan)}
            self._save(catalog)
            return trial / "preview"

    def discard_trial(self, project_id, branch_id):
        with self._locked() as catalog:
            project, _, directory = self._project(catalog, project_id)
            self._ready(project)
            branch, location = self._branch(project, directory, branch_id)
            if branch["trial"]:
                trial = location / branch["trial"]["id"]
                branch["trial"] = None
                self._save(catalog)
                shutil.rmtree(trial)

    def remove_branch(self, project_id, branch_id):
        with self._locked() as catalog:
            project, _, directory = self._project(catalog, project_id)
            self._ready(project)
            _, location = self._branch(project, directory, branch_id)
            del project["branches"][branch_id]
            self._save(catalog)
            shutil.rmtree(location)

    def apply(self, project_id, branch_id):
        with self._main_write_lock(project_id) as (catalog, project, root, directory):
            self._ready(project)
            branch, location = self._branch(project, directory, branch_id)
            metadata = branch["trial"]
            if not metadata or metadata["applied"]:
                raise WorkspaceError("Prepare a fresh trial before applying changes.")
            trial = location / metadata["id"]
            plan = read_json(trial / "plan.json")
            current = self._main(root)
            if current.files != plan["main"] or current.directories != frozenset(plan["directories"]):
                raise StaleTrialError("Main changed after the trial was prepared. Prepare a fresh trial.")
            branch_tree = walk_tree(location / "files")
            preview = walk_tree(trial / "preview")
            expected = dict(plan["main"])
            for path, change in plan["changes"].items():
                if path in branch_tree.directories or branch_tree.files.get(path) != change["after"]:
                    raise StaleTrialError(f"The branch changed after preparation: {path}")
                if change["after"] is None:
                    expected.pop(path, None)
                    if path in preview.files or path in preview.directories:
                        raise StaleTrialError(f"A deleted file was recreated in the trial: {path}")
                else:
                    expected[path] = change["after"]
            if any(preview.files.get(path) != value for path, value in expected.items()):
                raise StaleTrialError("Reviewed files were edited in the trial. Prepare a fresh trial.")
            base = self._base(branch, location)
            self._integrate(
                catalog, project, root, directory, current, plan["changes"], trial / "payload", metadata,
                rebase=(branch, {path: change["after"] for path, change in plan["changes"].items()}),
                origin={"branch_id": branch_id, "base": {path: base.get(path) for path in plan["changes"]}},
            )
            return len(plan["changes"])

    def undo(self, project_id):
        with self._main_write_lock(project_id) as (catalog, project, root, directory):
            self._ready(project)
            if not project["last"]:
                raise WorkspaceError("There is no integration to undo.")
            last = directory / project["last"]
            journal = read_json(last / "journal.json")
            plan = {path: {"before": change["after"], "after": change["before"]}
                    for path, change in journal["changes"].items()}
            source_trial = next((branch["trial"] for branch in project["branches"].values()
                                 if branch["trial"] and branch["trial"]["id"] == journal["trial_id"]), None)
            # Workspaces written before 2026-12 have no branch origin in the journal.
            branch = project["branches"].get(journal.get("branch_id"))
            self._integrate(catalog, project, root, directory, self._main(root),
                            plan, last / "before", None, journal["created_directories"], source_trial,
                            rebase=(branch, journal["base"]) if branch else None)
            return len(plan)

    def recover(self, project_id):
        with self._main_write_lock(project_id) as (catalog, project, root, directory):
            if project["pending"]:
                self._rollback(catalog, project, root, directory)

    def _integrate(self, catalog, project, root, directory, initial, plan, payload,
                   trial, remove_directories=(), reopen_trial=None, rebase=None, origin=None):
        created = set()
        for path, change in plan.items():
            if initial.files.get(path) != change["before"] or path in initial.directories:
                raise WorkspaceError(f"Main has newer changes at {path}.")
            checked_path(root, path)
            if change["after"] is not None:
                created.update(parent.as_posix() for parent in PurePosixPath(path).parents
                               if parent.parts and parent.as_posix() not in initial.directories)
        transaction_id = _identifier()
        transaction = directory / transaction_id
        transaction.mkdir(mode=0o700)
        (transaction / "before").mkdir()
        (transaction / "after").mkdir()
        try:
            for path, change in plan.items():
                if change["before"] is not None:
                    copy_file(checked_path(root, path), transaction / "before" / path,
                              change["before"], durable=True)
                if change["after"] is not None:
                    copy_file(checked_path(payload, path), transaction / "after" / path,
                              change["after"], durable=True)
            if self._main(root) != initial:
                raise WorkspaceError("Main changed during integration preparation. Review it again.")
            write_json(transaction / "journal.json", {
                "changes": plan, "created_directories": sorted(created),
                "trial_id": trial["id"] if trial is not None else None,
                **(origin or {}),
            })
            sync_directory(directory)
        except BaseException:
            shutil.rmtree(transaction, ignore_errors=True)
            raise
        project["pending"] = transaction_id
        try:
            self._save(catalog)
        except Exception:
            # A failed directory sync can follow the catalog replacement.
            # Keep the journal whenever the catalog may already reference it.
            try:
                pending = read_json(self.catalog)["projects"][directory.name]["pending"]
            except (OSError, KeyError, TypeError, ValueError):
                pending = transaction_id
            if pending != transaction_id:
                shutil.rmtree(transaction, ignore_errors=True)
            raise
        try:
            for path, change in plan.items():
                self._write_change(root, path, change["before"], change["after"], transaction / "after",
                                   self._staging(transaction_id))
            self._remove_empty(root, remove_directories)
        except Exception as error:
            try:
                self._rollback(catalog, project, root, directory)
            except Exception as recovery_error:
                raise WorkspaceError(f"Integration interrupted. Recovery required: {recovery_error}") from error
            raise WorkspaceError(f"Integration was rolled back: {error}") from error
        old_last = project["last"]
        project["last"] = transaction_id if trial is not None else None
        project["pending"] = None
        if trial is not None:
            trial["applied"] = True
        if reopen_trial is not None:
            reopen_trial["applied"] = False
        if rebase is not None:
            branch, values = rebase
            branch["applied_base"] = branch.get("applied_base", {}) | values
        self._save(catalog)
        if old_last:
            shutil.rmtree(directory / old_last, ignore_errors=True)
        if trial is None:
            shutil.rmtree(transaction, ignore_errors=True)

    @staticmethod
    def _staging(transaction_id):
        return f".boughshift-{transaction_id}-"

    @staticmethod
    def _remove_staged(root, changes, prefix):
        """Remove partial copies left in Main when an integration was killed."""
        folders = {parent for path in changes for parent in PurePosixPath(path).parents[:1]}
        for relative in folders:
            folder = checked_path(root, relative.as_posix()) if relative.parts else root
            if folder.is_dir():
                for leftover in folder.iterdir():
                    if leftover.name.startswith(prefix):
                        leftover.unlink()

    @staticmethod
    def _write_change(root, path, expected, value, source, prefix):
        target = checked_path(root, path)
        if fingerprint(target) != expected:
            raise WorkspaceError(f"Main changed during integration: {path}")
        if value is None:
            if target.exists():
                target.unlink()
                sync_directory(target.parent)
        else:
            copy_file(checked_path(source, path), target, value, durable=True, prefix=prefix)

    @staticmethod
    def _remove_empty(root, directories):
        for relative in sorted(directories, key=lambda path: path.count("/"), reverse=True):
            path = checked_path(root, relative)
            try:
                path.rmdir()
            except OSError as error:
                if error.errno not in {errno.ENOENT, errno.ENOTEMPTY, errno.EEXIST}:
                    raise
            else:
                sync_directory(path.parent)

    def _rollback(self, catalog, project, root, directory):
        transaction = directory / project["pending"]
        journal = read_json(transaction / "journal.json")
        current = self._main(root)
        for path, change in journal["changes"].items():
            if path in current.directories or current.files.get(path) not in (
                change["before"], change["after"]
            ):
                raise WorkspaceError(f"Recovery would overwrite an external edit: {path}")
            checked_path(root, path)
        staging = self._staging(project["pending"])
        self._remove_staged(root, journal["changes"], staging)
        for path, change in journal["changes"].items():
            if current.files.get(path) != change["before"]:
                self._write_change(root, path, current.files.get(path), change["before"],
                                   transaction / "before", staging)
        self._remove_empty(root, journal["created_directories"])
        project["pending"] = None
        self._save(catalog)
        shutil.rmtree(transaction, ignore_errors=True)
