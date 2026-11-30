"""Exercise the desktop workflow from a source checkout with python -m tools.check_desktop."""

import os
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

from PySide6.QtCore import Qt, QTimer
from PySide6.QtGui import QDesktopServices
from PySide6.QtTest import QTest
from PySide6.QtWidgets import (
    QApplication, QDialog, QDialogButtonBox, QInputDialog, QListWidget, QMessageBox, QStyle, QStyleOptionViewItem,
)

from boughshift.desktop import Desktop
from boughshift.workspace import Store


class DesktopWorkflow(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.app = QApplication([])
        cls.app.setApplicationName("Boughshift")

    def setUp(self):
        directory = TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.root = Path(directory.name)
        self.store = Store(self.root / "state")

    def show_window(self, width=1120):
        window = Desktop(self.store)
        window.resize(width, 540)
        window.show()
        self.addCleanup(window.close)
        self.assertTrue(QTest.qWaitForWindowActive(window))
        self.wait_for_review(window)
        return window

    def wait_for_review(self, window):
        for _ in range(300):
            if window.worker is None:
                if self.app.platformName() == "offscreen" and not window.isActiveWindow():
                    window.activateWindow()
                    self.assertTrue(QTest.qWaitForWindowActive(window))
                return
            QTest.qWait(10)
        self.fail("The desktop operation did not finish.")

    @staticmethod
    def click(widget):
        QTest.mouseClick(widget, Qt.MouseButton.LeftButton)

    def press(self, key, modifiers=Qt.KeyboardModifier.NoModifier):
        widget = self.app.focusWidget()
        self.assertIsNotNone(widget)
        QTest.keyClick(widget, key, modifiers)

    def respond_to_dialog(self, response):
        """Send keys after the modal dialog enters its event loop."""
        outcomes = []
        timer = QTimer(self.app)
        timer.setSingleShot(True)

        def respond():
            dialog = self.app.activeModalWidget()
            if dialog is None:
                outcomes.append(AssertionError("Expected a modal dialog."))
                return
            try:
                response(dialog)
            except Exception as error:
                outcomes.append(error)
                dialog.reject()

        timer.timeout.connect(respond)
        timer.start(60)
        return timer, outcomes

    def sample(self, window):
        self.click(window.load_sample)
        self.wait_for_review(window)
        return Path(window.project["path"])

    def test_sample_workflow(self):
        window = self.show_window()
        self.assertTrue(window.load_sample.isVisible())
        main = self.sample(window)
        original_css = (main / "style.css").read_bytes()
        original_page = (main / "index.html").read_bytes()
        self.assertEqual(self.app.focusWidget(), window.change_list)

        self.press(Qt.Key.Key_Down)
        self.assertEqual(window.change_list.currentItem().text(1), "Conflict")
        self.assertIn("+Leave at 10:00.", window.diff.toPlainText())
        self.press(Qt.Key.Key_Space)
        self.assertFalse(window.prepare.isEnabled())

        self.press(Qt.Key.Key_Down)
        self.press(Qt.Key.Key_Space)
        self.assertIn("#24332e", window.diff.toPlainText())
        self.assertIn("1 of 2 eligible", window.trial_status.text())
        self.press(Qt.Key.Key_F5)
        self.wait_for_review(window)
        self.assertEqual(self.app.focusWidget(), window.change_list)
        self.assertEqual(window.change_list.currentItem().text(0), "style.css")
        self.assertEqual(window._selection(), ["style.css"])
        for next_widget in (window.comparison_path, window.diff, window.prepare):
            self.press(Qt.Key.Key_Tab)
            self.assertEqual(self.app.focusWidget(), next_widget)
        self.press(Qt.Key.Key_Space)
        self.wait_for_review(window)

        trial = Path(window.trial_path.text())
        self.assertIn("#24332e", (trial / "style.css").read_text())
        self.assertIn(b"North Ridge field guide", original_page)
        self.assertEqual((trial / "index.html").read_bytes(), original_page)
        self.assertEqual((trial / "route.txt").read_text(), "Leave at 09:00.\n")
        self.assertFalse((trial / "palette.txt").exists())
        self.assertEqual((main / "style.css").read_bytes(), original_css)
        self.assertEqual(self.app.focusWidget(), window.open_trial)
        window.change_list.setFocus()
        self.press(Qt.Key.Key_Space)
        self.assertEqual(window._selection(), ["style.css"])

        window.open_trial.setFocus()
        with patch.object(QDesktopServices, "openUrl", return_value=True) as open_url:
            self.press(Qt.Key.Key_Space)
            self.assertEqual(open_url.call_args.args[0].toLocalFile(), str(trial))

        def apply_files(dialog):
            self.assertIsInstance(dialog, QDialog)
            listed_files = dialog.findChild(QListWidget)
            self.assertEqual([listed_files.item(i).text() for i in range(listed_files.count())], ["style.css"])
            buttons = dialog.findChild(QDialogButtonBox)
            self.assertTrue(buttons.button(QDialogButtonBox.StandardButton.Cancel).isDefault())
            apply = next(button for button in buttons.buttons() if button.text() == "Apply Files")
            apply.setFocus()
            QTest.keyClick(apply, Qt.Key.Key_Space)

        (trial / "build-output.txt").write_text("temporary")
        self.press(Qt.Key.Key_Tab)
        self.assertEqual(self.app.focusWidget(), window.apply)
        timer, errors = self.respond_to_dialog(apply_files)
        self.press(Qt.Key.Key_Space)
        self.assertFalse(timer.isActive())
        self.assertEqual(errors, [])
        self.wait_for_review(window)
        self.assertIn("Applied 1 file", window.trial_status.text())
        self.assertEqual(window._selection(), ["style.css"])
        self.assertEqual(self.app.focusWidget(), window.undo_apply)
        self.assertEqual((main / "style.css").read_bytes(), (trial / "style.css").read_bytes())
        self.assertEqual((main / "route.txt").read_text(), "Leave at 09:00.\n")
        self.assertFalse((main / "palette.txt").exists())
        self.assertFalse((main / "build-output.txt").exists())

        timer, errors = self.respond_to_dialog(self.answer_yes)
        self.press(Qt.Key.Key_Space)
        self.assertFalse(timer.isActive())
        self.assertEqual(errors, [])
        self.wait_for_review(window)
        self.assertEqual((main / "style.css").read_bytes(), original_css)
        self.assertEqual((main / "index.html").read_bytes(), original_page)
        self.assertEqual((main / "route.txt").read_text(), "Leave at 09:00.\n")

    def test_stale_trial_can_be_discarded_and_reprepared(self):
        window = self.show_window(width=640)
        main = self.sample(window)
        original_css = (main / "style.css").read_bytes()
        files = window.change_list
        option = QStyleOptionViewItem()
        option.initFrom(files)
        option.rect = files.visualItemRect(files.topLevelItem(2))
        option.features = QStyleOptionViewItem.ViewItemFeature.HasCheckIndicator
        checkbox = files.style().subElementRect(QStyle.SubElement.SE_ItemViewItemCheckIndicator, option, files)
        QTest.mouseClick(files.viewport(), Qt.MouseButton.LeftButton, pos=checkbox.center())
        self.assertEqual(window._selection(), ["style.css"])
        self.click(window.prepare)
        self.wait_for_review(window)
        previous_trial = Path(window.trial_path.text())
        (main / "index.html").write_text("A newer version of Main")

        def accept_apply(dialog):
            box = dialog.findChild(QDialogButtonBox)
            apply = next(button for button in box.buttons() if button.text() == "Apply Files")
            apply.click()

        stale_messages = []

        def dismiss_stale_error():
            dialog = self.app.activeModalWidget()
            if isinstance(dialog, QMessageBox):
                stale_messages.append(dialog.text())
                dialog.accept()

        timer, errors = self.respond_to_dialog(accept_apply)
        error_timer = QTimer(self.app)
        error_timer.timeout.connect(dismiss_stale_error)
        error_timer.start(50)
        self.click(window.apply)
        self.assertFalse(timer.isActive())
        self.assertEqual(errors, [])
        try:
            self.wait_for_review(window)
        finally:
            error_timer.stop()
        self.assertEqual(len(stale_messages), 1)
        self.assertIn("Main changed", stale_messages[0])
        self.assertIn("Trial out of date", window.trial_status.text())
        self.assertTrue(window.discard_stale.isVisible())
        self.assertFalse(window.apply.isVisible())
        self.assertEqual((main / "style.css").read_bytes(), original_css)

        timer, errors = self.respond_to_dialog(self.answer_yes)
        self.click(window.discard_stale)
        self.assertFalse(timer.isActive())
        self.assertEqual(errors, [])
        self.wait_for_review(window)
        self.assertFalse(previous_trial.exists())
        self.assertEqual(window._selection(), ["style.css"])
        self.click(window.prepare)
        self.wait_for_review(window)
        trial = Path(window.trial_path.text())
        self.assertEqual((trial / "index.html").read_text(), "A newer version of Main")
        self.assertTrue(window.apply.isVisible())

    def test_create_branch_and_review_long_path(self):
        main = self.root / ("long-project-name-" * 6)
        main.mkdir()
        self.store.register(main, "Long-path project")
        window = self.show_window(width=640)

        def name_branch(dialog):
            self.assertIsInstance(dialog, QInputDialog)
            QTest.keyClicks(self.app.focusWidget(), "Review branch")
            self.press(Qt.Key.Key_Return)

        timer, errors = self.respond_to_dialog(name_branch)
        self.click(window.new_branch)
        self.assertFalse(timer.isActive())
        self.assertEqual(errors, [])
        self.wait_for_review(window)
        self.assertEqual(window.branch["name"], "Review branch")
        self.assertIn("No branch changes", window.trial_status.text())
        filename = "a-long-file-name-" * 7 + ".txt"
        branch = self.store.branch_path(*window.location)
        (branch / filename).write_text("branch edit")
        window.navigation.setFocus()
        self.press(Qt.Key.Key_Up)
        self.assertTrue(window.new_branch.isVisible())
        self.press(Qt.Key.Key_Down)
        self.wait_for_review(window)
        self.assertEqual(self.app.focusWidget(), window.navigation)
        self.assertEqual(window.comparison_path.text(), filename)
        self.assertEqual(window.main_path.text(), str(main))
        window.comparison_path.setFocus()
        self.press(Qt.Key.Key_A, Qt.KeyboardModifier.ControlModifier)
        self.press(Qt.Key.Key_C, Qt.KeyboardModifier.ControlModifier)
        self.assertEqual(self.app.clipboard().text(), filename)

    def test_interrupted_integration_offers_recovery(self):
        main = self.root / "project"
        main.mkdir()
        (main / "theme.txt").write_text("light")
        project = self.store.register(main)
        branch_id = self.store.create_branch(project, "Evening")
        branch = self.store.branch_path(project, branch_id)
        (branch / "theme.txt").write_text("dark")
        self.store.prepare(project, branch_id, ["theme.txt"])
        with patch.object(self.store, "_write_change", side_effect=KeyboardInterrupt):
            with self.assertRaises(KeyboardInterrupt):
                self.store.apply(project, branch_id)
        window = self.show_window()
        self.assertTrue(window.recover_integration.isVisible())
        self.assertFalse(window.apply.isVisible())
        timer, errors = self.respond_to_dialog(self.answer_yes)
        self.click(window.recover_integration)
        self.assertFalse(timer.isActive())
        self.assertEqual(errors, [])
        self.wait_for_review(window)
        self.assertIsNone(self.store.list_projects()[project]["pending"])
        self.assertEqual((main / "theme.txt").read_text(), "light")
        self.assertTrue(window.apply.isVisible())

    def answer_yes(self, dialog):
        self.assertIsInstance(dialog, QMessageBox)
        yes = dialog.button(QMessageBox.StandardButton.Yes)
        yes.setFocus()
        QTest.keyClick(yes, Qt.Key.Key_Space)


if __name__ == "__main__":
    if not os.environ.get("DISPLAY") and not os.environ.get("WAYLAND_DISPLAY"):
        os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
    unittest.main(verbosity=2)
