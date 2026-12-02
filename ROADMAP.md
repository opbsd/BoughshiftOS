# BoughshiftOS master roadmap

BoughshiftOS is an independent, general-purpose Linux distribution for user control,
customization, and reversible experimentation. See the [official vision](VISION.md)
and [architecture](docs/ARCHITECTURE.md).

**Current phase** · Phase 01, Independent Core\
**Current work** · [STATUS.md](STATUS.md) names the next actionable task and the verified revision.\
**Checkpoints** · [STATUS.md](STATUS.md) links the current engineering and documentation handoffs.

## Phases and exit gates

Each phase file owns its milestones, acceptance checks, and task IDs. A phase
may start a task when that task's prerequisites are met. Keep workspace
regressions active throughout. The independent serial preview supplies useful
Phase 01 evidence while Phase 00 is open. Phase 05 integrity work may run ahead
of the native desktop, and compatible hardware probes may run before Phase 11.

- [Phase 00 · Baseline Reconciliation and Stabilization](docs/phases/00-baseline.md) — **IN_PROGRESS**.
  P00-M01 audited and documented the candidate. P00-M02 integrated and froze
  the internal baseline. License adoption remains open in P00-T07.
- [Phase 01 · Independent Core](docs/phases/01-independent-core.md) — **IN_PROGRESS**.
  Build from documented independent inputs and pass automated UEFI console checks on
  a supported build host. P01-M01 verified clean-build normalization,
  managed build tree reuse and recovery, build provenance, and upstream
  source verification. P01-M02 verified the isolated musl bootstrap and
  proceeds to the desktop ABI, init and console qualification.
- [Phase 02 · Native Build Infrastructure and Package Ecosystem](docs/phases/02-package-ecosystem.md) — **TODO**.
  Install, update and remove signed native packages with recovery. P02-M01 specifies
  package and trust contracts. P02-M02 verifies transactions, recovery and early
  self-hosting. It uses Phase 01 toolchain and ABI evidence.
- [Phase 03 · Persistent and Installable System](docs/phases/03-installable-system.md) — **TODO**.
  Install to a disposable disk, remove the ISO, boot from disk and update without
  losing user data. P03-M01 verifies installed boot. P03-M02 covers persistent
  updates and uses Phase 02 transactions.
- [Phase 04 · Desktop Foundation](docs/phases/04-desktop-foundation.md) — **TODO**.
  Use a graphical Wayland session and complete Field Notes on the independent
  system. P04-M01 qualifies the native runtime. ABI evidence from Phase 01 enables
  early work, and Phases 02 and 03 support the installed session gate.
- [Phase 05 · Workspace Engine Hardening](docs/phases/05-workspace-engine.md) — **IN_PROGRESS**.
  Pass integrity, scale and migration gates with measured limits. P05-M01 covers
  integrity and compatibility. P05-M02 covers scale and integration. Conflict
  acknowledgement and transaction recovery passed engine verification.
  Phase 04 supplies native desktop validation.
- [Phase 06 · Advanced User Control](docs/phases/06-user-control.md) — **TODO**.
  Preview, authorize, apply and reverse supported settings from shared backends.
  P06-M01 delivers managed settings and profiles on the Phase 03 system, with the
  GUI on Phase 04.
- [Phase 07 · System Timeline](docs/phases/07-system-timeline.md) — **TODO**.
  Trace managed changes and recover an operation through its owning backend. P07-M01
  records managed history from the Phase 02 package and Phase 06 settings backends.
- [Phase 08 · System Branching](docs/phases/08-system-branching.md) — **TODO**.
  Boot, verify, promote or roll back a system variant on a disposable disk. P08-M01
  tests safe deployments using Phase 02 packages, Phase 03 boot and storage, and
  Phase 07 history.
- [Phase 09 · Inspector and Security](docs/phases/09-inspector-security.md) — **TODO**.
  Validate opt-in observation and independently test any enforcement policies.
  P09-M01 separates observation from policy, with Phase 03 user boundaries and Phase
  07 events where relevant.
- [Phase 10 · Boughshift Composer](docs/phases/10-composer.md) — **TODO**.
  Build, audit and install a custom image from a validated manifest. P10-M01
  verifies declarative images through the Phase 02 build, Phase 03 installer and
  Phase 06 profile contracts.
- [Phase 11 · Hardware, Compatibility and Performance](docs/phases/11-hardware-compatibility.md) — **TODO**.
  Publish a tested support matrix with reproducible compatibility and performance
  evidence. P11-M01 qualifies hardware and applications using the installed desktop
  from Phases 03 and 04.
- [Phase 12 · Public Release Readiness](docs/phases/12-release-readiness.md) — **TODO**.
  Sign, deploy, update and recover a Stable release candidate on the stated support
  matrix. P12-M01 qualifies the release candidate after packaging, installation,
  desktop, workspace and hardware gates, with owner-approved licensing.
- [Phase 13 · Long-term Desktop Evolution](docs/phases/13-desktop-evolution.md) — **DEFERRED**.
  Evaluate optional original desktop components once the independent distribution is
  reliable. P13-M01 evaluates modular improvements after a Stable release and a
  demonstrated unmet need.

## Future scope

Balanced is the primary configuration. Qualify the common system before
expanding the supported profile set. Phase 03 owns the installer foundation.
Phase 06 owns supported settings profiles. Evaluate their integration and
additional configurations in the [profile direction](docs/PROFILES.md).

The [idea catalog](docs/IDEAS.md) maps broader proposals to existing features
and candidate phases. Adding a proposal leaves the current task order and
phase exit gates in force. Scheduling new scope requires an owner decision
and an update to its owning phase plan.

## Desktop design brief

The owner found the current prototype generic and AI-looking. The next iteration should feel like a desktop utility that someone designed around the files and the decisions at hand. Start with Qt Widgets, the system font and palette, and the icon theme. Use one normal toolbar, a compact project/branch navigator, a file list, and a resizable review area. In the review area, show the file name, the versions being compared, and the change itself. Use native menus for secondary actions and place common actions where they apply.

- Let the current project, branch, and file names supply the visual hierarchy. Remove the internal brand banner, all-caps labels, decorative panels, and large regions that mainly contain empty space.
- Use consistent native list density, normal title bars, visible focus, and an obvious distinction between the highlighted file and the files checked for integration. Give action icons an accessible name and a useful tooltip.
- Give each workflow state one obvious next action. Show what is selected before preparing a trial, where to open the trial once it is ready, and which files will be applied. Put paths and counts where they help users make that decision.
- Label changes and conflicts in text as well as color. For keyboard use, verify focus order, moving through files, checking files, opening the trial, and reaching Apply and Undo.
- Use the platform's light and dark palettes. Review at standard and fractional scale and in a narrow desktop window. Keep long paths readable and available to copy. Prefer short labels, native scroll bars, and resizable panes.
- Use native controls and practical files for the preview. Avoid gradients, glass effects, marketing cards, decorative badges, and generic illustrations. Review real screenshots before choosing any custom styling.

Study Dolphin for compact navigation, path visibility, and contextual controls. Study Meld for hierarchy between a change list and a diff. Use the KDE guidelines for control placement and keyboard conventions. Draw from these interaction patterns and design Boughshift's own trial and apply workflow. [Dolphin handbook and screenshots](https://docs.kde.org/trunk_kf6/en/dolphin/dolphin/using-dolphin.html) · [Meld file comparison guide](https://help.gnome.org/meld/file-mode.html) · [KDE Human Interface Guidelines](https://develop.kde.org/hig/)

## Reference material

- [Current status, results and next task](STATUS.md)
- [Feature specifications](docs/FEATURES.md), [idea catalog](docs/IDEAS.md)
  and [profile direction](docs/PROFILES.md)
- [Open issues and known limitations](docs/KNOWN_ISSUES.md)
- [Development workflow](docs/DEVELOPMENT.md) and [verification procedures](docs/TESTING.md)
- [Architecture decision records](docs/decisions/README.md)
- [Native UEFI milestone](docs/checkpoints/2026-11-30-native-verification.md) and [historical Arch image](docs/checkpoints/2026-11-30-live-image.md)
