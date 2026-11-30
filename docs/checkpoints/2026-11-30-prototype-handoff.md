# 2026-11-30 · Prototype handoff

## Current state

Boughshift 0.1.0 runs as a PySide6 desktop app on Linux. It has a local state catalog, independent branch copies, a file review with conflict detection, integration trials, guarded Apply, Undo Last Apply, and recovery for an interrupted integration. The Field Notes sample demonstrates a branch CSS change, a newer main headline, an unselected note, and a route conflict. [Project roadmap](../../ROADMAP.md) · [Run and try the demo](../../README.md)

The local checkout is on `main`. The public GitHub repository was verified to have no refs. The local `origin` is configured for it. At the checkpoint, the existing app sources and these documents are local working-tree files with no commit. [GitHub repository](https://github.com/opbsd/BoughshiftOS)

## Verification

- Reran `python -m unittest discover -s tests -v` during this handoff. All 11 tests passed. They cover selective integration, binary files and basic permissions, stale trials, conflicts, undo, and interrupted writes.
- Checked `python -m boughshift --version` during the handoff. It returned Boughshift 0.1.0.
- During prototype development, a Qt smoke run passed on KDE/Wayland and with the offscreen backend. It exercised the demo, selective checkboxes, text diff, preparation, apply, and undo. The wheel also built in scratch storage. The Qt smoke script was temporary and is not in the repository.
- QEMU and the UEFI firmware package were present locally. `mkarchiso` was unavailable. No Boughshift live image or installer has been built or tested.

## Remaining work

The prototype uses full copies and supports ordinary files. Workspace limitations and the distinction between a trial folder and an execution sandbox are documented in the README. It has no distribution session, installer, upgrade process, or physical hardware support evidence.

The project owner specifically requested a more human desktop design. The current global stylesheet hard-codes a dark palette and gives too much emphasis to boxed regions and static labels. Phase 1 is a layout and interaction redesign of the current app. The roadmap captures the platform references and the checks to use.

## Resume from here

1. Open this checkout and inspect `git status --short --branch` and `git remote -v`.
2. Run the engine tests and launch the demo with a temporary `--state-dir` as shown in the roadmap.
3. Start Phase 1 in `boughshift/desktop.py` and `boughshift/__main__.py`. Review the first pass using native Qt styling before deciding whether focused styling is needed. Preserve the core trial flow and verify that the redesign can be driven by keyboard.
4. Record the first verified GUI redesign in a new checkpoint and update the roadmap's next action.
