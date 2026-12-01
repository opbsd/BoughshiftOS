# Boughshift OS roadmap

## Start here

**Stage:** Independent x86-64 native preview. Boughshift now builds its base from upstream Linux, musl, BusyBox, and CPython sources.

**Latest checkpoint:** [2026-11-30 · Native UEFI verification](docs/checkpoints/2026-11-30-native-verification.md).

**Next change:** Choose the source-built graphical runtime and record its dependency set and build order. Keep the native serial check passing at each step. Use the existing workspace app and Field Notes workflow as the acceptance check.

[Public GitHub repository](https://github.com/opbsd/BoughshiftOS)

## Product direction

Boughshift OS is a Linux distribution designed around projects and integration trials. Start with an ordinary folder, create a branch, and edit it with regular desktop applications. Select the changes you want to keep. The system prepares a real folder that combines those changes with the current main project. Open the trial, run a build or inspect an asset, then apply the reviewed files. Main can continue to evolve while a branch is open.

For example, a game developer can test a lighting branch against the latest working build, bring across a shader and its textures, leave other experimental assets behind, and recover the previous files if needed. The product should also work for folders that have never used Git.

File comparison and branching have established precedents. Boughshift's focus is the complete workflow for regular folders, especially testing a selected set of changes against current main before applying it. Judge new features by whether they make that workflow clearer, safer, or more useful. [Meld](https://meld.app/) · [BranchFS research](https://arxiv.org/abs/2602.08199)

The owner chose an independent distribution with the upstream Linux kernel and
Boughshift's own build and system configuration. The native image uses neither
an Arch package base nor Linux From Scratch. The earlier Arch live image is a
desktop prototype and a reference for the workflow.

## Desktop design brief

The owner found the current prototype generic and AI-looking. The next iteration should feel like a desktop utility that someone designed around the files and the decisions at hand. Start with Qt Widgets, the system font and palette, and the icon theme. Use one normal toolbar, a compact project/branch navigator, a file list, and a resizable review area. In the review area, show the file name, the versions being compared, and the change itself. Use native menus for secondary actions and place common actions where they apply.

- Let the current project, branch, and file names supply the visual hierarchy. Remove the internal brand banner, all-caps labels, decorative panels, and large regions that mainly contain empty space.
- Use consistent native list density, normal title bars, visible focus, and an obvious distinction between the highlighted file and the files checked for integration. Give action icons an accessible name and a useful tooltip.
- Give each workflow state one obvious next action. Show what is selected before preparing a trial, where to open the trial once it is ready, and which files will be applied. Put paths and counts where they help users make that decision.
- Label changes and conflicts in text as well as color. For keyboard use, verify focus order, moving through files, checking files, opening the trial, and reaching Apply and Undo.
- Use the platform's light and dark palettes. Review at standard and fractional scale and in a narrow desktop window. Keep long paths readable and available to copy. Prefer short labels, native scroll bars, and resizable panes.
- Use native controls and practical files for the preview. Avoid gradients, glass effects, marketing cards, decorative badges, and generic illustrations. Review real screenshots before choosing any custom styling.

Study Dolphin for compact navigation, path visibility, and contextual controls. Study Meld for hierarchy between a change list and a diff. Use the KDE guidelines for control placement and keyboard conventions. Draw from these interaction patterns and design Boughshift's own trial and apply workflow. [Dolphin handbook and screenshots](https://docs.kde.org/trunk_kf6/en/dolphin/dolphin/using-dolphin.html) · [Meld file comparison guide](https://help.gnome.org/meld/file-mode.html) · [KDE Human Interface Guidelines](https://develop.kde.org/hig/)

## Repository layout

### Existing files

- `boughshift/__main__.py` starts the PySide6 application.
- `boughshift/desktop.py` owns the native Qt Widgets flow and background jobs.
- `boughshift/workspace.py` owns project and branch state, review plans, trials, apply, undo, and recovery.
- `boughshift/filesystem.py` owns file comparison, copies, checked paths, and durable writes.
- `boughshift/demo.py` provides the Field Notes demo. `tests/` holds automated regression tests.
- `tools/check_desktop.py` exercises the desktop workflow with Qt keyboard and mouse events.
- [`system/native/`](system/native/README.md) holds the native source lock, kernel and BusyBox configuration, and initramfs files. `tools/build_native.sh` builds the preview and `tools/run_native_vm.py` opens or checks its serial console.
- [`packaging/arch/`](packaging/arch/README.md) and [`system/archiso/`](system/archiso/README.md) record the historical desktop prototype build.
- `.github/workflows/checks.yml` runs the engine tests, the desktop checks, and the native build and UEFI check.
- `pyproject.toml` holds Python packaging and the launcher. [README.md](README.md) explains the public workflow.
- `AGENTS.md` points to this roadmap. `docs/checkpoints/` holds dated records.

### Add as the work needs them

- `system/session/` for reusable session defaults and desktop integration files when they are needed.
- `system/installer/` for the installer's configuration and Boughshift-specific integration.
- Extend `tools/` with repeatable build and VM checks. Keep image files, VM disks, generated screenshots, local project data, and keys out of source control. Store release artifacts and test evidence in their appropriate release or local locations.

Keep the desktop and session as clients of the workspace engine. Preserve the app entry point so that branch and trial work can be tested on an existing Linux desktop without rebuilding an image. Keep boot profiles, installation code, and packaging outside the workspace engine.

## Phases and acceptance checks

### Phase 0 · Working prototype — verified

The prototype registers folders, creates a branch copy, shows changed files, makes a trial from a selection, applies reviewed files, and undoes the last integration. It rejects conflicts and stale trials and can roll back an interrupted integration. The prototype ships a demo and a command-line entry point. See the checkpoint for the limits of the verification.

### Phase 1 · Native desktop redesign — verified

1. Capture the baseline from the sample in a real KDE/Wayland session. Record what competes with the file list, what is hard to identify by keyboard, and where the transition to a trial is unclear.
2. Replace the prototype styling and layout in the current Qt Widgets code. Start with the system style. Use project and branch navigation, a checkable file view, a resizable comparison view, and one action area that reflects the current stage. Keep project registration, branch creation, file opening, discard, undo, and recovery reachable.
3. Exercise empty, populated, conflict, trial-ready, stale, and recovery states. Check visible focus, keyboard-only review, text and checkbox contrast, long filenames, and light and dark settings.
4. Write a short GUI workflow check that can run again after packaging. Use the existing demo and a temporary state directory.

**Acceptance:** A user can create a branch, select a subset of files, inspect the diff, open the trial, apply, and undo without losing track of the current project or destination. Verify on Wayland with mouse and keyboard. Capture actual screenshots of the file review and trial-ready states. The engine tests still pass.

### Phase 2 · Arch package and bootable live image — historical prototype

1. The app builds from a committed source snapshot with Arch's Python packaging tools. The installed desktop entry and Field Notes workflow passed in an isolated pacman installation. See the [package checkpoint](docs/checkpoints/2026-11-30-arch-package.md).
2. Use Archiso for an x86-64 UEFI live image. Start with a small Plasma Wayland session and a visible Boughshift entry point. Include a file manager, terminal, editor or browser for the demo, and working network and audio services. Reuse the base kernel, firmware, and session components.
3. Build the image from recorded inputs. Keep the build command, package manifest, and checksum with the build results. Use QEMU with UEFI firmware and, where available, KVM. The live session should use a normal user for daily work.

**Acceptance:** The ISO boots into the graphical session in QEMU. A clean guest runs the included demo without internet access and completes Prepare, Open, Apply, and Undo. Record the exact image checksum, UEFI test mode, and observed guest behavior before calling it bootable. [Archiso](https://wiki.archlinux.org/title/archiso) · [QEMU system emulation](https://www.qemu.org/docs/master/system/)

### Independent native base and desktop — current

1. Verified: Build the x86-64 kernel and userspace from pinned upstream sources.
   Boot the native initramfs through UEFI and run the Field Notes trial as a
   regular user in an offline QEMU guest. See the
   [verification checkpoint](docs/checkpoints/2026-11-30-native-verification.md).
2. Select a source-built graphical runtime for Python and Qt, then launch the
   workspace app on Wayland. Verify selective Prepare, Open, Apply, and Undo.
3. Establish native packaging and self-hosting milestones. Record which
   toolchain components are supplied by the initial build host.

### Phase 3 · Data integrity and realistic project sizes — planned

1. Test the engine on disposable copies of realistic projects, including binaries, nested paths, ignored metadata, low disk space, and a project edited by another program. Measure runtime and storage for full copies before choosing an optimization. Evaluate reflinks where available and keep a regular copy fallback.
2. Document and test supported file types and metadata. Improve exclusion controls, disk estimates, cancellation, and post-crash recovery where those tests show gaps. Treat symlink and file/directory collisions as explicit cases. Keep the rule that an unresolved conflict requires a user decision.
3. Document or version state changes before an upgrade needs to read older workspaces. Verify upgrade and failed-update paths with saved fixture data.

**Acceptance:** A failed or interrupted operation preserves existing user files or offers actionable recovery. Apply excludes extra files generated inside the trial by a build. Measure the larger fixture on the actual filesystem and record any support limits. The engine preserves the correct outcome after restarting it.

### Phase 4 · Installation and desktop integration — planned

1. Use an existing installer foundation with a small Boughshift configuration. Establish a UEFI install path for a deliberately selected blank virtual disk. Add user creation, locale, storage, boot, and login configuration. Test disk selection and failure recovery before expanding partitioning support.
2. Add an entry point from the file manager and launch ordinary apps with the selected working folder. Start with opening and registering a folder from Dolphin. Keep Main, Branch, and Trial visible when switching between them.
3. Test project creation, trial persistence, and recovery after logging out or rebooting. Cover at least one normal project in the user's home directory and one independently mounted test volume.

**Acceptance:** Install to a disposable virtual disk, eject the ISO, and boot from the installed system. The unprivileged account can create a branch and trial, reboot, and reopen both. Verify a file-manager-initiated branch and record any unsupported install or storage configurations.

### Phase 5 · Updates, hardware, and release readiness — planned

1. Define how Boughshift releases and updates its own packages and images. Establish signing and key handling for the package feed and publish checksums alongside ISO artifacts.
2. Verify updating an installed system with persisted project data. Provide documented recovery, diagnostic collection with private paths omitted where practical, and a known way back to a usable session after a failed update.
3. Audit licenses and attribution for shipped source, assets, and packages before making distribution claims. Document installation, use on real projects, and supported hardware. Bring the install and the core workflow through their checks on physical hardware before advertising that hardware as supported.
4. Add automated app, package, and image checks where they remove repeated manual work. Track unresolved regressions and publish a release checklist and known limitations.

**Acceptance:** A fresh install, an update that preserves existing state, and recovery are verified on the stated support matrix. Release artifacts are traceable to the source commit, checksums, build inputs, and recorded tests. Maintain the matrix and regression checks for later releases.

## Verification and handoff

From a source checkout on Linux with PySide6 available:

```sh
python -m boughshift --version
python -m unittest discover -s tests -v
QT_QPA_PLATFORM=wayland python -m tools.check_desktop
python -m boughshift --state-dir "$(mktemp -d)"
```

Load the sample, select only `style.css`, and prepare a trial. Open its `index.html` and check that it shows the dark palette from the branch with the newer headline from main. Apply and verify that main accepts the CSS, the route conflict keeps its main version, and the unselected palette note stays out. Undo and verify that the original CSS returns while the newer headline is preserved.

Use this roadmap as a living map of decisions and phases. At a phase boundary, significant course correction, release, or unfinished handoff, add `docs/checkpoints/YYYY-MM-DD-short-topic.md`. Record what changed, what was verified and how, what remains, and the next concrete action. Include the source commit or clarify when work is only local. Add a short link at the top of this file and update the current phase. Verify older evidence against the checkout before relying on it.
