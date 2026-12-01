# 2026-12-01 · Baseline audit and project direction

[Previous checkpoint](2026-11-30-native-verification.md) · [Roadmap](../../ROADMAP.md) · [Current status](../../STATUS.md)

## Repository snapshot

- Local branch `project-roadmap` started clean, without tracked edits,
  untracked or ignored files reported. Its HEAD and the local and remote
  `native-verification` refs were
  `ba9d854cf3658c647287941c1963084119b94902`. `project-roadmap` is local and
  has no configured upstream.
- `origin/HEAD` points to public `main` at
  `ba417f0aeae65c025db4e24870539ad375ee4d2d`. The two remote branches are
  `main` and `native-verification`. The latter is 11 commits ahead, with
  zero commits unique to main.
- [PR #1](https://github.com/opbsd/BoughshiftOS/pull/1) is the only PR
  returned by the repository listing. It is open, ready for review and
  mergeable, with no review or discussion recorded at the snapshot. Its
  synthetic merge commit is `3e24dc04c40ced7328b32a3fae8ea92652114353`,
  with tree `02b239004f332c01e77f5dfd0ebeadaef15dbbbb`, equal to the local
  candidate tree. Verify refs again before an authorized integration.
- [v2026.11.30](https://github.com/opbsd/BoughshiftOS/releases/tag/v2026.11.30)
  tags public main and is a prerelease. Its single, 1,755,371,520-byte asset
  `boughshift-2026.11.30-x86_64.iso` is the historical Arch/Plasma image.
  GitHub reports asset SHA-256
  `0c7d524f1635e68d0b80aedf7404c33934375269d8e9f9e073cbb732d0763e82`.
  This audit checked release metadata. Historical boot evidence is in the
  [live image checkpoint](2026-11-30-live-image.md).
- Ignored paths cover Python caches, venvs, build, dist, and egg metadata.
  `.directory` is tracked and sets a KDE icon. The local user cache outside
  the checkout contained all seven locked inputs. Test output stayed in
  temporary directories. Git and GitHub contain no declared project license.

## Pull request review

Read the full 13-file diff from the public base to the PR head, the tests, and
the code each change relies on.

- `.gitattributes` sets LF on text. `.github/workflows/checks.yml` adds
  Ubuntu CI on push, PR and dispatch. Its jobs cover Python/PySide6 and the
  locked sources/UEFI paths. CI permissions are read-only and checkout
  credentials are not persisted. Action tags, apt dependencies and PySide6
  range still limit supply-chain pinning. [BSH-022](../KNOWN_ISSUES.md#bsh-022)
- `boughshift/filesystem.py`, `boughshift/workspace.py` and
  `tests/test_workspace.py` add transaction-namespaced temporary copies,
  optional per-branch applied fingerprints and Undo origin data, a default
  long-name fix and five regression tests. Existing fields remain readable
  when optional keys are absent. Tests cover re-Apply/Undo, an older journal
  shape, killed-write cleanup, long names and retained external edits. Old
  pending journals may leave temporary files created with the earlier prefix.
- `tools/build_native.sh`, `tools/run_native_vm.py`,
  `system/native/kernel.config` and `system/native/rootfs/etc/passwd` handle
  multiarch GCC, static CPython module generation, profile modes, Kconfig
  validation, Unix sockets for group lookup, BusyBox login, OVMF discovery
  and serial failure diagnostics. An independent Arch build confirmed the
  locked sources, static outputs and UEFI guest. Cache invalidation and
  broader firmware/host qualification remain open.
- `README.md`, `ROADMAP.md`, `system/native/README.md` and the added
  `docs/checkpoints/2026-11-30-native-verification.md` document the branch
  and replace the missing reference on main with the committed checkpoint.
  Arch packaging, the historical Archiso profile and the Qt GUI are outside
  the PR diff. The historical package and current host GUI were also exercised.

**Assessment.** PR #1 is a suitable controlled candidate for the native serial
preview. No new regression was observed in the exercised workflows. A
pre-existing stale deletion guard defect was reproduced on both revisions.
Fix it and rerun the gates before freezing the internal baseline. Integration
order is an owner decision. See [P00-T05 and P00-T06](../phases/00-baseline.md)
and [BSH-021](../KNOWN_ISSUES.md#bsh-021).

## Verification

- Public main: all **11** engine tests passed in a temporary Git archive.
  Each disposable stale-deletion case reproduced the same behavior on main
  and the candidate. A directory replacing a selected deletion in Branch
  or Trial after Prepare is treated as absence, and Apply removes the Main
  file. The normal suites do not cover either case.
- Candidate: all **16** engine tests passed, plus **4** desktop tests on
  offscreen Qt and **4** on Arch KDE/Wayland, using Python 3.14.10 and
  PySide6 6.12.0. Launcher reported `Boughshift 0.1.0`. The desktop check
  uses simulated mouse and keyboard events on the real Wayland backend and
  stubs external opening. Manual file-manager and browser opening, theme and
  scale acceptance were outside this pass.
- A clean build from a Git archive of the candidate succeeded on Arch x86-64
  with GCC 16.2.1, GNU ld 2.47, six jobs, and all seven source or patch
  digests verified. The first attempt stopped at a missing host `bc`.
  Signed Arch packages for `bc` and `mtools` were verified and extracted into
  a temporary tools directory for the successful retry. The local ISO passed
  its `SHA256SUMS` entry,
  `1256e006e48968aadf17143f123376f8d9c712550a167e722e4784f0e837e114`.
  CPython reported an unsupported upstream musl/GCC tier for this configuration.
  The optical image has an embedded El Torito partition. The build tool
  warned that the outer ISO has no `/EFI/BOOT` directory for file-copy USB
  preparation.
- QEMU 11.1.3, KVM, Arch OVMF and 512 MiB RAM booted the CI push artifact and
  the locally built ISO. Both passed UEFI, UID 1000, and offline Field Notes:
  selected CSS plus current Main, only CSS applied, and successful Undo.
  No guest disk or NIC was attached and Secure Boot was disabled.
- The [historical Arch package recipe](../../packaging/arch/README.md) rebuilt
  v0.1.0-1 from the candidate. All **16** package-time engine tests and the
  desktop entry check passed. The archive contained the launcher and
  desktop entry. SHA-256
  `b485c4cc4a842ff78076b6bfaf1b5db13aa8dcd6f6733b7401f344d4a3ec0bd8`.
  No fresh installed-package check or historical ISO boot was performed.
- Bash syntax, checkout LF attributes and Git whitespace checks passed.
  Physical hardware, Secure Boot, Windows/WSL execution, actual disk-full
  or power-loss recovery, upstream signing chains and native installer and
  packages were outside the verified scope. The native installer and packages
  are Phase 03 and Phase 02 work.

### CI artifacts and reproducibility

Both jobs passed in the [push run 46526723777](https://github.com/opbsd/BoughshiftOS/actions/runs/46526723777)
and the [PR run 46527800139](https://github.com/opbsd/BoughshiftOS/actions/runs/46527800139).
Each CI job built on Ubuntu 24.04 with GCC 13.3.0 and each native job
uploaded a `boughshift-native` artifact. The binary ISO digests matched
their respective published `SHA256SUMS` files after download.

- Push ISO SHA-256
  `cbd383ebb03ad3d341ae19b1c21a82c1466ad4e617d8074b2e3301f8bb484b3b`.
- PR ISO SHA-256
  `a760f6987824456fa8a5b4566dd1f3a1bc67d717da524db7d7a51d3819b7c5fa`.
- Both extracted `/efi.img` files had SHA-256
  `6f9cc204baf3d6eebda728d965b7eaea5ee4a25693823e83e0a8fd1d22103b35`.
  Both ISOs were 17,950,720 bytes, with matching primary volume creation and
  modification times. Byte comparison found 26 changed bytes in ISO
  directory and Rock Ridge timestamp records. Initramfs, FAT and embedded
  path differences are hypotheses for other build variations. The observed
  pair points first to normalization of the outer ISO.
  [Repeat the comparison](../TESTING.md#reproducibility).

## Documentation verification

Checked internal Markdown paths and heading anchors across the repository.
The 14 phases, 19 milestones, 60 task IDs, 23 issue IDs and nine ADRs pass
reference and status checks. The current task and last completed task agree
with Phase 00. The desktop design brief retains its existing text. The
complete diff contains 36 Markdown files. Git whitespace validation passes.

## Decisions, documentation and resumption

- The accepted direction is a general-purpose independent Linux distribution.
  The earlier Arch image remains a historical reference. Integration Trials
  remain a distinctive workspace feature with the current-Main and selective
  Apply invariants. [VISION.md](../../VISION.md) · [ADR-001](../decisions/0001-independence.md)
- The current preview keeps static musl. glibc is the leading desktop ABI
  hypothesis pending tests. Toolchain, init, package engine, filesystem,
  desktop, release and future privilege models have proposed ADRs.
  [Decision index](../decisions/README.md)
- Updated the [contributor protocol](../../AGENTS.md), public [README](../../README.md),
  [roadmap](../../ROADMAP.md) and [native build guide](../../system/native/README.md).
  Added [STATUS](../../STATUS.md), [vision](../../VISION.md), architecture,
  feature, testing, development and issue guides, 14 phase plans, nine ADRs
  and their index, and this checkpoint. All changes are local documentation.
- Phase 00, milestone P00-M02, is current. Begin with P00-T05 in a new
  development session. Check Git and ongoing PR work, add regression
  cases using disposable projects, then reject selected deletions whose path
  has become a directory. PR reconciliation and project licensing await
  the owner. Native reproducibility and other core decisions are tracked in
  Phase 01.
