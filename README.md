# Boughshift OS

Boughshift OS is an independent Linux distribution in development, built
around **integration trials**. The first native preview builds its kernel and
console runtime from upstream sources using Boughshift's own build and boot
configuration. [Native preview build and UEFI VM instructions](system/native/README.md)

In the workspace app, create a
branch from a project folder, edit it with your regular tools, then select the
changes you want to bring back. A trial opens as an ordinary folder that
combines the *current* main project and exactly those selected changes. Open it
in your editor, run a build or inspect a preview before touching main.

This repository contains the first runnable desktop prototype, v0.1.0.

See the [project roadmap](ROADMAP.md) for the next milestone and development checkpoints.

## Run on Linux

Requires Python 3.11+ and PySide6. From the repository:

```sh
python -m boughshift
```

If PySide6 is missing, install the project in a virtual environment:

```sh
python -m venv .venv
.venv/bin/python -m pip install -e .
.venv/bin/boughshift
```

User data lives under `$XDG_DATA_HOME/boughshift`, defaulting to
`~/.local/share/boughshift`. Use `--state-dir /path/to/data` for separate storage.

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
  so you can keep editing the same file and apply it again. Text diffs support UTF-8 files up to 128 KiB. Binary files
  can be selected and integrated as whole files.
- A trial stays available until you discard it. Apply rechecks main and the
  selected branch files. Edits to existing reviewed files in the trial require
  a new trial. Extra files produced in the trial, such as build output, stay
  there.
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

The earlier Arch-based desktop image is recorded in the
[prototype checkpoint](docs/checkpoints/2026-11-30-live-image.md).
