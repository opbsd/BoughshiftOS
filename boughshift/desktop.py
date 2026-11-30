"""Qt interface for selecting, rehearsing and applying project changes."""

from pathlib import Path

from PySide6.QtCore import QObject, QRunnable, QSignalBlocker, Qt, QThreadPool, QUrl, Signal, Slot
from PySide6.QtGui import QAction, QDesktopServices, QFontDatabase, QIcon, QKeySequence
from PySide6.QtWidgets import (
    QDialog,
    QDialogButtonBox,
    QFileDialog,
    QHBoxLayout,
    QHeaderView,
    QInputDialog,
    QLabel,
    QLineEdit,
    QListWidget,
    QMainWindow,
    QMessageBox,
    QPlainTextEdit,
    QPushButton,
    QSplitter,
    QStyle,
    QToolBar,
    QTreeWidget,
    QTreeWidgetItem,
    QVBoxLayout,
    QWidget,
)

from .demo import create_demo
from .workspace import StaleTrialError

ROLE = Qt.ItemDataRole.UserRole


def label(text=""):
    widget = QLabel(text)
    widget.setTextFormat(Qt.TextFormat.PlainText)
    return widget


def path_field(name):
    field = QLineEdit()
    field.setReadOnly(True)
    field.setAccessibleName(name)
    return field


def show_path(field, path):
    field.setText(path)
    field.setCursorPosition(0)
    field.setToolTip(path)


def file_count(count):
    return f"{count} file" if count == 1 else f"{count} files"


class WorkerSignals(QObject):
    finished = Signal(object, object)


class Worker(QRunnable):
    def __init__(self, action):
        super().__init__()
        self.action = action
        self.signals = WorkerSignals()

    def run(self):
        try:
            result = self.action()
        except Exception as error:
            self.signals.finished.emit(None, error)
        else:
            self.signals.finished.emit(result, None)


class ChangeList(QTreeWidget):
    def keyPressEvent(self, event):
        item = self.currentItem()
        if event.key() == Qt.Key.Key_Space and item:
            if item.flags() & Qt.ItemFlag.ItemIsUserCheckable:
                state = (Qt.CheckState.Unchecked if item.checkState(0) == Qt.CheckState.Checked
                         else Qt.CheckState.Checked)
                item.setCheckState(0, state)
            event.accept()
            return
        super().keyPressEvent(event)


class Desktop(QMainWindow):
    def __init__(self, store):
        super().__init__()
        self.store = store
        self.projects = {}
        self.changes = []
        self.loaded = False
        self.stale_trials = set()
        self.worker = None
        self.finished = None
        self.operation_focus = None
        self.resize(1120, 620)
        self._build()
        self._load()

    def _action(self, title, trigger, *, icon=None, fallback=None, shortcut=None, tooltip=None):
        action = QAction(title, self)
        if icon:
            action.setIcon(QIcon.fromTheme(icon, self.style().standardIcon(fallback)))
        if shortcut:
            action.setShortcut(shortcut)
        if tooltip:
            action.setToolTip(tooltip)
            action.setStatusTip(tooltip)
        action.triggered.connect(trigger)
        return action

    @staticmethod
    def _button(title, trigger):
        button = QPushButton(title)
        button.clicked.connect(trigger)
        return button

    def _build(self):
        self.add = self._action(
            "&Add Folder…", self._register, icon="folder-new",
            fallback=QStyle.StandardPixmap.SP_FileDialogNewFolder,
            shortcut=QKeySequence.StandardKey.Open, tooltip="Register a project folder",
        )
        self.create = self._action(
            "&New Branch…", self._create, icon="vcs-branch",
            fallback=QStyle.StandardPixmap.SP_FileDialogNewFolder,
            shortcut=QKeySequence.StandardKey.New, tooltip="Create a copy of Main for this branch",
        )
        self.open_main = self._action(
            "Open &Main", lambda: self._open("main"), icon="folder-open",
            fallback=QStyle.StandardPixmap.SP_DirOpenIcon, tooltip="Open the main project folder",
        )
        self.open_branch = self._action("Open &Branch", lambda: self._open("branch"))
        self.refresh = self._action(
            "&Refresh", self._scan, icon="view-refresh", fallback=QStyle.StandardPixmap.SP_BrowserReload,
            shortcut=QKeySequence.StandardKey.Refresh, tooltip="Read the current Main and Branch files",
        )
        self.demo = self._action("Load &Sample Project", self._demo)
        self.remove = self._action("&Delete Branch…", self._remove_branch)
        self.select_eligible = self._action("Select All Eligible Files", lambda: self._check_eligible(True))
        self.clear_selection = self._action("Clear File Selection", lambda: self._check_eligible(False))
        self.undo = self._action("&Undo Last Apply…", self._undo, shortcut=QKeySequence.StandardKey.Undo)
        self.recover = self._action("&Recover Integration…", self._recover)
        self.discard = self._action("&Discard Trial…", self._discard)

        project_menu = self.menuBar().addMenu("&Project")
        project_menu.addActions([self.add, self.demo, self.open_main])
        branch_menu = self.menuBar().addMenu("&Branch")
        branch_menu.addActions([self.create, self.open_branch, self.refresh])
        branch_menu.addSeparator()
        branch_menu.addActions([self.select_eligible, self.clear_selection])
        branch_menu.addSeparator()
        branch_menu.addAction(self.remove)
        trial_menu = self.menuBar().addMenu("&Trial")
        trial_menu.addActions([self.discard, self.undo, self.recover])

        toolbar = QToolBar("Workspace", self)
        toolbar.setMovable(False)
        toolbar.setFloatable(False)
        toolbar.setToolButtonStyle(Qt.ToolButtonStyle.ToolButtonTextBesideIcon)
        toolbar.addActions([self.add, self.create])
        toolbar.addSeparator()
        toolbar.addActions([self.open_main, self.open_branch, self.refresh])
        self.addToolBar(toolbar)
        for action in toolbar.actions():
            control = toolbar.widgetForAction(action)
            if not action.isSeparator():
                control.setAccessibleName(action.text().replace("&", ""))
                control.setFocusPolicy(Qt.FocusPolicy.TabFocus)

        body = QWidget()
        layout = QVBoxLayout(body)
        self.setCentralWidget(body)

        main_location = QHBoxLayout()
        main_label = QLabel("Main &folder")
        self.main_path = path_field("Main folder")
        main_label.setBuddy(self.main_path)
        main_location.addWidget(main_label)
        main_location.addWidget(self.main_path, 1)
        layout.addLayout(main_location)

        split = QSplitter(Qt.Orientation.Horizontal)
        split.setChildrenCollapsible(False)
        layout.addWidget(split, 1)

        navigator = QWidget()
        nav = QVBoxLayout(navigator)
        nav.setContentsMargins(0, 0, 0, 0)
        self.navigation = QTreeWidget()
        self.navigation.setColumnCount(1)
        self.navigation.setHeaderHidden(True)
        self.navigation.setAccessibleName("Projects and branches")
        self.navigation.setUniformRowHeights(True)
        self.navigation.setMinimumWidth(132)
        self.navigation.currentItemChanged.connect(self._navigate)
        nav.addWidget(label("Projects and branches"))
        nav.addWidget(self.navigation, 1)
        split.addWidget(navigator)

        files = QWidget()
        file_layout = QVBoxLayout(files)
        file_layout.setContentsMargins(0, 0, 0, 0)
        self.change_list = ChangeList()
        self.change_list.setColumnCount(2)
        self.change_list.setHeaderLabels(["File", "Change"])
        self.change_list.header().setStretchLastSection(False)
        self.change_list.header().setSectionResizeMode(0, QHeaderView.ResizeMode.Stretch)
        self.change_list.header().setSectionResizeMode(1, QHeaderView.ResizeMode.ResizeToContents)
        self.change_list.setAccessibleName("Branch changes")
        self.change_list.setAccessibleDescription("Use the arrow keys to compare files and Space to include a file.")
        self.change_list.setRootIsDecorated(False)
        self.change_list.setUniformRowHeights(True)
        self.change_list.setAlternatingRowColors(True)
        self.change_list.setAllColumnsShowFocus(True)
        self.change_list.setMinimumWidth(165)
        self.change_list.currentItemChanged.connect(self._preview_diff)
        self.change_list.itemChanged.connect(self._controls)
        file_layout.addWidget(label("Branch changes"))
        file_layout.addWidget(self.change_list, 1)
        split.addWidget(files)

        comparison = QWidget()
        diff_layout = QVBoxLayout(comparison)
        diff_layout.setContentsMargins(0, 0, 0, 0)
        self.comparison_path = path_field("Compared file")
        self.diff = QPlainTextEdit()
        self.diff.setAccessibleName("File comparison, current Main to Branch")
        self.diff.setFont(QFontDatabase.systemFont(QFontDatabase.SystemFont.FixedFont))
        self.diff.setReadOnly(True)
        self.diff.setLineWrapMode(QPlainTextEdit.LineWrapMode.NoWrap)
        self.diff.setMinimumWidth(240)
        diff_layout.addWidget(label("Current Main → Branch"))
        diff_layout.addWidget(self.comparison_path)
        diff_layout.addWidget(self.diff, 1)
        split.addWidget(comparison)
        split.setStretchFactor(0, 0)
        split.setStretchFactor(1, 0)
        split.setStretchFactor(2, 1)
        split.setSizes([185, 275, 640])

        self.trial_status = label()
        self.trial_status.setWordWrap(True)
        layout.addWidget(self.trial_status)
        self.trial_location = QWidget()
        trial_location = QHBoxLayout(self.trial_location)
        trial_location.setContentsMargins(0, 0, 0, 0)
        trial_label = QLabel("Trial Fold&er")
        self.trial_path = path_field("Trial folder")
        trial_label.setBuddy(self.trial_path)
        trial_location.addWidget(trial_label)
        trial_location.addWidget(self.trial_path, 1)
        layout.addWidget(self.trial_location)

        actions = QHBoxLayout()
        self.load_sample = self._button("Load &Sample Project", self.demo.trigger)
        self.new_branch = self._button("New Branch…", self.create.trigger)
        self.prepare = self._button("Prepare Tr&ial", self._prepare)
        self.open_trial = self._button("&Open Trial", lambda: self._open("trial"))
        self.apply = self._button("App&ly Reviewed Files…", self._apply)
        self.undo_apply = self._button("&Undo Last Apply…", self.undo.trigger)
        self.recover_integration = self._button("&Recover Integration…", self.recover.trigger)
        self.discard_stale = self._button("&Discard Trial…", self.discard.trigger)
        for button in (
            self.load_sample, self.new_branch, self.prepare, self.open_trial, self.apply,
            self.undo_apply, self.recover_integration, self.discard_stale,
        ):
            actions.addWidget(button)
        actions.addStretch()
        layout.addLayout(actions)

        focus_order = (
            *(toolbar.widgetForAction(action) for action in
              (self.add, self.create, self.open_main, self.open_branch, self.refresh)),
            self.main_path, self.navigation, self.change_list, self.comparison_path, self.diff,
            self.trial_path, self.load_sample, self.new_branch, self.prepare, self.open_trial,
            self.apply, self.undo_apply, self.recover_integration, self.discard_stale,
        )
        for first, second in zip(focus_order, focus_order[1:]):
            QWidget.setTabOrder(first, second)
        self.statusBar()

    @property
    def location(self):
        item = self.navigation.currentItem()
        return item.data(0, ROLE) if item else (None, None)

    @property
    def project(self):
        return self.projects.get(self.location[0], {})

    @property
    def branch(self):
        return self.project.get("branches", {}).get(self.location[1], {})

    def _load(self, location=None):
        previous = self.location
        chosen = location or previous
        keep_review = chosen == previous
        selected = self._selection() if keep_review else []
        current_path = self._current_path() if keep_review else None
        self.projects = self.store.list_projects()
        with QSignalBlocker(self.navigation):
            self.navigation.clear()
            target = None
            for project_id, project in sorted(self.projects.items(), key=lambda pair: pair[1]["name"].casefold()):
                parent = QTreeWidgetItem(self.navigation, [project["name"]])
                parent.setData(0, ROLE, (project_id, None))
                parent.setToolTip(0, project["path"])
                if project_id == chosen[0]:
                    target = parent
                for branch_id, branch in sorted(project["branches"].items(),
                                                key=lambda pair: pair[1]["name"].casefold()):
                    child = QTreeWidgetItem(parent, [branch["name"]])
                    child.setData(0, ROLE, (project_id, branch_id))
                    child.setToolTip(0, branch["name"])
                    if (project_id, branch_id) == chosen:
                        target = child
                parent.setExpanded(True)
            if target is None and self.navigation.topLevelItemCount():
                target = self.navigation.topLevelItem(0)
                target = target.child(0) or target
            self.navigation.setCurrentItem(target)
        self._navigate(selected=selected, current_path=current_path)

    def _navigate(self, *_items, selected=(), current_path=None):
        title = [entry["name"] for entry in (self.project, self.branch) if entry]
        self.setWindowTitle(" — ".join([*title, "Boughshift"]))
        show_path(self.main_path, self.project.get("path", ""))
        self._set_changes([], loaded=False)
        self._scan(selected=selected, current_path=current_path)

    def _scan(self, *, selected=None, current_path=None):
        if not self.branch or self.worker or self.project.get("pending"):
            return
        project, branch = self.location
        selected = self._selection() if selected is None else selected
        current_path = current_path or self._current_path()
        self._run(
            lambda: self.store.review(project, branch), "Reading project files…",
            lambda changes: self._set_changes(changes, selected=selected, current_path=current_path),
        )

    def _set_changes(self, changes, *, loaded=True, selected=(), current_path=None):
        self.changes = changes
        self.loaded = loaded
        trial = self.branch.get("trial")
        reviewed = set(trial["paths"]) if trial else set()
        checked = reviewed if trial else set(selected)
        statuses = {change.path: change.status for change in changes}
        with QSignalBlocker(self.change_list):
            self.change_list.clear()
            target = None
            for path in sorted(statuses.keys() | reviewed):
                status = statuses.get(path, "Reviewed")
                item = QTreeWidgetItem(self.change_list, [path, status])
                item.setData(0, ROLE, path)
                item.setToolTip(0, path)
                item.setFlags(Qt.ItemFlag.ItemIsEnabled | Qt.ItemFlag.ItemIsSelectable)
                if path in reviewed or (not trial and status != "Conflict"):
                    if not trial:
                        item.setFlags(item.flags() | Qt.ItemFlag.ItemIsUserCheckable)
                    item.setCheckState(0, Qt.CheckState.Checked if path in checked else Qt.CheckState.Unchecked)
                if status == "Conflict":
                    item.setToolTip(1, "Main and Branch changed this path independently or use incompatible file types.")
                if path == current_path:
                    target = item
            if target is None:
                target = self.change_list.topLevelItem(0)
            self.change_list.setCurrentItem(target)
        self._preview_diff(target)
        self._controls()

    def _selection(self):
        items = (self.change_list.topLevelItem(row) for row in range(self.change_list.topLevelItemCount()))
        return [item.data(0, ROLE) for item in items if item.checkState(0) == Qt.CheckState.Checked]

    def _check_eligible(self, checked):
        state = Qt.CheckState.Checked if checked else Qt.CheckState.Unchecked
        with QSignalBlocker(self.change_list):
            for row in range(self.change_list.topLevelItemCount()):
                item = self.change_list.topLevelItem(row)
                if item.flags() & Qt.ItemFlag.ItemIsUserCheckable:
                    item.setCheckState(0, state)
        self._controls()

    def _current_path(self):
        item = self.change_list.currentItem()
        return item.data(0, ROLE) if item else None

    def _preview_diff(self, item, *_):
        path = item.data(0, ROLE) if item else ""
        show_path(self.comparison_path, path)
        if not path or not self.loaded:
            self.diff.clear()
            return
        try:
            self.diff.setPlainText(self.store.diff(*self.location, path))
        except Exception as error:
            self.diff.setPlainText(str(error))

    def _controls(self, *_):
        project, branch = self.project, self.branch
        trial = branch.get("trial")
        pending = bool(project.get("pending"))
        ready = self.worker is None
        can_review = bool(branch) and not pending
        applied = bool(trial and trial["applied"])
        stale = bool(trial and trial["id"] in self.stale_trials)
        can_undo = bool(project.get("last")) and not pending
        selected = len(self._selection())
        conflicts = sum(not change.selectable for change in self.changes)
        eligible = len(self.changes) - conflicts

        if pending:
            message = "Recover the interrupted integration before changing this project."
        elif not project:
            message = "Add a folder to start, or try the sample project."
        elif not branch:
            message = "Create a branch to review changes before bringing them into Main."
        elif trial:
            count = file_count(len(trial["paths"]))
            if stale:
                message = "Trial out of date · Discard it and prepare a fresh trial."
            elif applied:
                message = f"Applied {count} to Main. The trial folder is still available."
            else:
                message = f"Trial ready · {count} to apply. Open the trial and check the combined project."
        elif not self.loaded:
            message = "Reading branch changes…" if not ready else "Refresh to read the branch changes."
        elif not self.changes:
            message = "No branch changes. Open the branch, edit its files, then refresh."
        else:
            conflict_count = "1 conflict" if conflicts == 1 else f"{conflicts} conflicts"
            message = f"{selected} of {eligible} eligible files selected · {conflict_count}"
            if not selected:
                message += " · Check files to include them in a trial."
        self.trial_status.setText(message)
        self.diff.setPlaceholderText("Select a changed file to compare it." if self.changes else "")

        trial_path = str(self.store.trial_path(*self.location, trial["id"])) if trial else ""
        if self.trial_path.text() != trial_path:
            show_path(self.trial_path, trial_path)
        self.trial_location.setVisible(bool(trial and not pending))

        for action, available in (
            (self.add, True), (self.demo, True), (self.create, project and not pending),
            (self.open_main, project), (self.open_branch, branch), (self.refresh, can_review),
            (self.remove, can_review), (self.discard, trial and not pending),
            (self.select_eligible, can_review and not trial and selected < eligible),
            (self.clear_selection, can_review and not trial and selected),
            (self.undo, can_undo), (self.recover, pending),
        ):
            action.setEnabled(ready and bool(available))
        for button, visible, enabled in (
            (self.load_sample, not project, True),
            (self.new_branch, project and not branch and not pending, True),
            (self.prepare, can_review and not trial, selected),
            (self.open_trial, trial and not pending, True),
            (self.apply, trial and not applied and not stale and not pending, True),
            (self.undo_apply, applied and can_undo, True),
            (self.recover_integration, pending, True),
            (self.discard_stale, stale and not pending, True),
        ):
            button.setVisible(bool(visible))
            button.setEnabled(ready and bool(enabled))
        for button, primary in (
            (self.prepare, not trial and bool(selected)),
            (self.open_trial, bool(trial and not stale and not applied)),
            (self.undo_apply, applied and can_undo),
            (self.recover_integration, pending),
            (self.discard_stale, stale),
        ):
            button.setDefault(bool(ready and primary and not button.isHidden()))
        self.navigation.setEnabled(ready)
        self.change_list.setEnabled(ready and can_review)
        self.main_path.setEnabled(bool(project))
        self.comparison_path.setEnabled(bool(self._current_path()))
        self.diff.setEnabled(bool(self._current_path()))

    def _run(self, action, message, finished=None):
        if self.worker:
            return
        if self.focusWidget() and self.focusWidget().isEnabled():
            self.operation_focus = self.focusWidget()
        self.finished = finished
        self.worker = Worker(action)
        self.worker.signals.finished.connect(self._finished)
        self.statusBar().showMessage(message)
        self._controls()
        QThreadPool.globalInstance().start(self.worker)

    @Slot(object, object)
    def _finished(self, result, error):
        callback = self.finished
        self.worker = None
        self.finished = None
        self.statusBar().clearMessage()
        if error:
            self.projects = self.store.list_projects()
            if isinstance(error, StaleTrialError) and self.branch.get("trial"):
                self.stale_trials.add(self.branch["trial"]["id"])
                self.operation_focus = self.discard_stale
            self._controls()
            self._message("Boughshift", str(error))
        elif callback:
            callback(result)
        else:
            self._load()
        self._controls()
        if not self.worker:
            focus, self.operation_focus = self.operation_focus, None
            if focus and focus.isEnabled() and focus.isVisible():
                focus.setFocus()

    def _register(self):
        folder = QFileDialog.getExistingDirectory(self, "Choose a project folder", str(Path.home()))
        if folder:
            self._run(lambda: self.store.register(folder), "Registering project…",
                      lambda project: self._load((project, None)))

    def _create(self):
        project, _ = self.location
        name, accepted = QInputDialog.getText(self, "Create Branch", "Branch name")
        if accepted and name.strip():
            self._run(lambda: self.store.create_branch(project, name), "Copying branch files…",
                      lambda branch: self._show_branch((project, branch)))

    def _demo(self):
        self._run(lambda: create_demo(self.store), "Preparing the sample project…", self._show_branch)

    def _show_branch(self, location):
        self._load(location)
        self.operation_focus = self.change_list

    def _after_trial_change(self, focus):
        self._load()
        self.operation_focus = focus

    def _prepare(self):
        project, branch = self.location
        selected = self._selection()
        self._run(lambda: self.store.prepare(project, branch, selected), "Building the integration trial…",
                  lambda _: self._after_trial_change(self.open_trial))

    def _open(self, kind):
        if kind == "main":
            path = Path(self.project["path"])
        elif kind == "branch":
            path = self.store.branch_path(*self.location)
        else:
            path = self.store.trial_path(*self.location, self.branch["trial"]["id"])
        if not path.is_dir() or not QDesktopServices.openUrl(QUrl.fromLocalFile(str(path))):
            self._message("Open Folder", f"The folder could not be opened.\n{path}")

    def _confirm_apply(self):
        paths = self.branch["trial"]["paths"]
        dialog = QDialog(self)
        dialog.setWindowTitle("Apply Reviewed Files")
        dialog.resize(520, 280)
        layout = QVBoxLayout(dialog)
        layout.addWidget(label(f"Apply {file_count(len(paths))} to Main · {self.project['name']}"))
        destination = path_field("Main destination")
        show_path(destination, self.project["path"])
        layout.addWidget(destination)
        files = QListWidget()
        files.setAccessibleName("Files to apply")
        files.setTextElideMode(Qt.TextElideMode.ElideNone)
        files.setHorizontalScrollMode(QListWidget.ScrollMode.ScrollPerPixel)
        files.addItems(paths)
        layout.addWidget(files, 1)
        buttons = QDialogButtonBox(QDialogButtonBox.StandardButton.Cancel)
        apply = buttons.addButton("Apply Files", QDialogButtonBox.ButtonRole.AcceptRole)
        cancel = buttons.button(QDialogButtonBox.StandardButton.Cancel)
        apply.setAutoDefault(False)
        cancel.setDefault(True)
        buttons.accepted.connect(dialog.accept)
        buttons.rejected.connect(dialog.reject)
        layout.addWidget(buttons)
        cancel.setFocus()
        return dialog.exec() == QDialog.DialogCode.Accepted

    def _apply(self):
        project, branch = self.location
        if self._confirm_apply():
            self._run(lambda: self.store.apply(project, branch), "Applying reviewed files…",
                      lambda _: self._after_trial_change(self.undo_apply))

    def _discard(self):
        project, branch = self.location
        trial_id = self.branch["trial"]["id"]
        if self._confirm("Discard Trial", "Delete the trial folder and any files generated in it?"):
            def discarded(_):
                self.stale_trials.discard(trial_id)
                self._after_trial_change(self.prepare)

            self._run(lambda: self.store.discard_trial(project, branch), "Discarding trial…", discarded)

    def _remove_branch(self):
        project, branch = self.location
        if self._confirm("Delete Branch", f"Delete “{self.branch['name']}” and its trial folder?"):
            self._run(lambda: self.store.remove_branch(project, branch), "Deleting branch…",
                      lambda _: self._load((project, None)))

    def _undo(self):
        project, _ = self.location
        if self._confirm("Undo Last Apply", f"Restore the files from the last apply to “{self.project['name']}”?"):
            self._run(lambda: self.store.undo(project), "Restoring previous files…",
                      lambda _: self._after_trial_change(self.open_trial))

    def _recover(self):
        project, _ = self.location
        if self._confirm("Recover Integration", f"Roll back the interrupted integration in “{self.project['name']}”?"):
            self._run(lambda: self.store.recover(project), "Recovering project…")

    def _message(self, title, message):
        box = QMessageBox(QMessageBox.Icon.Warning, title, message, parent=self)
        box.setTextFormat(Qt.TextFormat.PlainText)
        box.exec()

    def _confirm(self, title, message):
        box = QMessageBox(QMessageBox.Icon.Question, title, message,
                          QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.Cancel, self)
        box.setTextFormat(Qt.TextFormat.PlainText)
        box.setDefaultButton(QMessageBox.StandardButton.Cancel)
        return box.exec() == QMessageBox.StandardButton.Yes

    def closeEvent(self, event):
        if self.worker:
            self.statusBar().showMessage("Wait for the current operation to finish.")
            event.ignore()
        else:
            super().closeEvent(event)
