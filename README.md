# RootWeave

RootWeave is an independent, general-purpose Linux distribution in development.
Its goals are user control, customization, transparent system changes, and
reversible experimentation. See the [project vision](VISION.md),
[current status](STATUS.md), and [roadmap](ROADMAP.md). Contributors can start
with the [repository handoff instructions](AGENTS.md).

The independent x86-64 preview boots to a serial console and runs the Field Notes
workflow as a regular user. It uses upstream Linux, musl, BusyBox, and CPython
with RootWeave build and boot configuration.
[Native preview build and UEFI VM instructions](system/native/README.md)

The v0.1.0 workspace app runs on an existing Linux desktop. Create a branch
from a normal project folder, edit it with your usual tools, then select changes
to try against current Main. Open the resulting folder in normal apps before
applying the reviewed files.

## Run on Linux

Requires Python 3.11+ and PySide6. From the repository:

```sh
python -m rootweave
```

If PySide6 is missing, install the project in a virtual environment:

```sh
python -m venv .venv
.venv/bin/python -m pip install -e .
.venv/bin/rootweave
```

User data lives under `$XDG_DATA_HOME/rootweave`, defaulting to
`~/.local/share/rootweave`. Use `--state-dir /path/to/data` for separate storage.
To reopen an existing workspace catalog from an earlier build, pass its
original directory with `--state-dir`. Complete any pending recovery with
the version that started the operation before opening the catalog in RootWeave.

## Try the workflow

1. Click **Load Sample Project** and check `style.css` in **Branch changes**.
   Use the arrow keys to compare files and Space to check the highlighted
   file. Leave `palette.txt` unchecked. The conflict in `route.txt` prevents
   it from being included.
2. Click **Prepare Trial** and then **Open Trial**. Open `index.html` in a
   browser. The trial shows the dark palette from the branch alongside the
   updated headline already in main. **Open Main** shows the existing palette.
3. Click **Apply Reviewed Files** and check the destination folder and exact
   file list before confirming. **Undo Last Apply** restores the previous
   CSS. The headline and conflicting route remain as they were in main.

For your own work, choose **Add Folder**, then **New Branch**. Edit the branch
folder in your usual apps. Use **Refresh** (F5) to review additions, edits,
deletions and conflicts. The **Trial** menu contains discard, undo and recovery.

## Behavior and current limits

- Main, branch and trial files are compared by content and ordinary permission
  bits. The original branch snapshot distinguishes a main-only edit from a
  genuine conflict. Applying a file moves that snapshot forward for its branch,
  so you can continue editing and applying the same file. Text diffs support
  UTF-8 files up to 128 KiB. Binary files integrate as whole files.
- A trial stays available until you discard it. Apply rechecks main and the
  selected branch files. Edits to existing reviewed files in the trial require
  a new trial. Extra files produced in the trial, such as build output, stay
  there. If a reviewed deletion path becomes a directory in Branch or Trial,
  Apply refuses the stale Trial. [Stale deletion guard](docs/KNOWN_ISSUES.md#bsh-021)
- The latest integration per project can be undone if its affected paths still
  match the applied versions. Writes are replaced atomically per file. If an
  interruption leaves a pending journal, **Recover Integration** rolls it
  back when doing so preserves later external edits. Close or pause other
  writers during Apply, Undo and Recovery. Builds can still write to any
  absolute paths configured in their own tools. Project copies are workspaces,
  and running software from them uses your normal desktop privileges.
- The prototype makes full copies and is intended for small to medium local
  folders. It handles regular files and directory contents. Empty directory
  changes, symlinks, special files, file-to-directory replacements, and automatic
  conflict resolution are outside this prototype's integration model. VCS
  metadata (`.git`, `.hg`, `.svn`) is skipped.
- The current entry point runs as an app on an existing Linux desktop.

## Verification

```sh
python -m unittest discover -s tests -v
QT_QPA_PLATFORM=wayland python -m tools.check_desktop
```

Run the desktop check in a Wayland session. It creates temporary projects and
sends keyboard and mouse input to the window. Use `QT_QPA_PLATFORM=offscreen`
to run the same checks without displaying a window.

The [v2026.11.30 prerelease](https://github.com/opbsd/RootWeave/releases/tag/v2026.11.30)
contains the historical Arch-based Plasma prototype. See the
[live image checkpoint](docs/checkpoints/2026-11-30-live-image.md) for its evidence.
