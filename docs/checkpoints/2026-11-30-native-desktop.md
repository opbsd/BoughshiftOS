# 2026-11-30 · Native desktop workflow

[Previous checkpoint](2026-11-30-prototype-handoff.md) · [Roadmap](../../ROADMAP.md)

## Desktop milestone

The v0.1.0 app now uses Qt Widgets with the system style, palette, font, and icons. The old layout stacked the file list and diff, spent much of the height on separate project and branch lists, and displayed inactive trial commands throughout the workflow. The new window puts the project tree, checkable file list and comparison in three resizable panes.

The next trial action is marked by the system style. After preparation, the window shows the exact reviewed selection and the trial folder. Apply shows the main destination and every path in the stored trial plan before confirmation. The comparison shows the current Main and Branch files. If Apply detects a mismatch with the prepared trial, the window offers to discard it and prepare a fresh one.

## Verification

- Ran all 11 workspace tests and the four checks in `tools/check_desktop.py`. The desktop check covers branch creation, navigation, conflict selection, focus, copyable paths, trial preparation, opening, apply, undo, stale trials and recovery. The checks ran on KDE/Wayland and with Qt's offscreen backend.
- Used the active KDE/Wayland session with Breeze at 175% for the baseline and full-width review. Also used Breeze Light at an effective Qt scale of 100% in a roughly 640-pixel-wide window, with an isolated Qt configuration. Checked the file highlight, inclusion checkbox, diff scrollbars, keyboard focus and stage-specific commands in both palettes.
- Opened the trial folder in Dolphin from **Open Trial**. Firefox rendered the newer “North Ridge field guide” headline from Main with the dark CSS from the branch. The workflow verified that Apply copied only `style.css`, preserved the route and headline from Main, and omitted the unchecked palette note and generated build output. Undo restored the original CSS.
- Built the Python wheel from a temporary source copy and verified the launcher metadata and reported version. The wheel reported Boughshift 0.1.0.
- Spectacle captures of the baseline, file review and trial-ready states, along with the Firefox preview, are stored locally under `~/.local/state/boughshift/verification/2026-11-30/`.

## Remaining work

The sources and latest documents are local working-tree files on the initial `main` branch, with no source commit yet. The Arch package, live image and installer are pending. `makepkg` is available on the development machine.

Establish the source snapshot for packaging, then create `packaging/arch/` with the PKGBUILD and desktop launcher. Install the package in an Arch environment and rerun the Field Notes workflow from the installed entry point before working on the Archiso image.
