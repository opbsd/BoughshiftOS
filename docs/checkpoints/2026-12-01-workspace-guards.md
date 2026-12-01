# 2026-12-01 · Workspace guards and conflict acknowledgement

[Previous checkpoint](2026-12-01-baseline-reconciliation.md) · [Roadmap](../../ROADMAP.md) · [Current status](../../STATUS.md)

## Source and repository

`project-roadmap` is checked out locally at
`ba9d854cf3658c647287941c1963084119b94902`, with committed tree
`02b239004f332c01e77f5dfd0ebeadaef15dbbbb`. The existing local roadmap
and audit documents were preserved. The workspace changes are in
[`boughshift/workspace.py`](../../boughshift/workspace.py) and
[`tests/test_workspace.py`](../../tests/test_workspace.py).

Before edits, GitHub still reported [PR #1](https://github.com/opbsd/BoughshiftOS/pull/1)
open and mergeable. It was the only open PR. Its head and `native-verification`
matched local HEAD. Public `main` pointed to
`ba417f0aeae65c025db4e24870539ad375ee4d2d`, and the PR merge ref to
`3e24dc04c40ced7328b32a3fae8ea92652114353`. Both CI jobs passed on the
previously audited push and PR runs. This session made local working tree
changes only.

The two source snapshots were made from `git archive HEAD` with separate
patches to the engine and tests. The SHA-256 of each patch identifies the
source delta from the base revision.

- P00-T05 only, `38c992a5b15742f45d2c6f5193950a3fa5a5ff7e627c84f98a9d4b7ced3e3157`.
- P00-T05 and P05-T01, `0b6dd24aaf74ab14fd27b4ceeff06fc1ea2dcf38278a3b913d603eee5daa9396`.

## P00-T05 · Stale deletion guard

Both added tests failed before the fix with `StaleTrialError not raised`.
One places an empty directory at the deletion path in Branch. The other
puts a directory with build output at that path in Trial. `Store.apply`
now checks the directory inventory as well as file fingerprints at the
reviewed paths and refuses either replacement before integration starts.
The tests compare the Main inventory, catalog and original branch baseline,
and assert that the integration routine was never called. The existing
selective workflow still applies ordinary deletions and ignores unrelated
Trial output.

- All **18** engine tests passed. The desktop workflow passed **4** checks
  on offscreen Qt and **4** on KDE/Wayland.
- A clean native build verified all seven locked inputs. It ran on Arch
  Linux x86-64 with six jobs, GCC 16.2.1, GNU ld 2.47 and xorriso 1.5.8.pl02.
  Missing `bc` and `mtools` were supplied from signed Arch packages, verified
  and extracted into a disposable tools directory. CPython reported its
  upstream support-tier warning for musl/GCC. The outer ISO still carries
  the file-copy USB warning. Both limits are tracked in BSH-023.
- The ISO passed `sha256sum -c SHA256SUMS`. Its SHA-256 is
  `1e8ca34a10e75680ca6e134aa056784444e92ced9af78a656698b50327f1202d`.
- The native runner passed through QEMU 11.1.3, KVM and Arch OVMF 202608-1
  with 512 MiB RAM, Secure Boot disabled, and zero guest disks and NICs.
  The serial transcript reports Linux `6.18.66-boughshift`, Field Notes and
  `BOUGHSHIFT_NATIVE_CHECK_OK`. The runner checked UEFI and UID 1000. Field
  Notes applied only the CSS and restored it on Undo, preserving the Main
  headline and route. A separate serial probe verified the shipped module
  hash and passed both stale-deletion cases.

## P05-T01 · Conflict acknowledgement

Prepare accepts an explicit acknowledgement of a selected regular-file
conflict after rechecking both sides. Acknowledgement is scoped to one Trial.
Apply uses the existing transaction to advance the source branch baseline for
the applied paths. Undo restores those baseline entries and the reviewed Main
versions. Tests cover a deletion, incompatible file types, stale Main or
Branch fingerprints, and later Branch edits with Apply and Undo across two
branches and a restart. The client workflow is tracked in P05-T06.

- All **21** engine tests and **4** checks on offscreen Qt passed on the
  combined source. The first Wayland run failed on `Key_Up` in the long-path
  test because Qt had no focus widget. The standalone rerun passed all **4**
  Wayland checks using the same combined source.
- A rebuild reused the locked-input work directory and staged the combined
  engine in a new ISO. Its checksum verified and equals
  `42ea614a9124ee3132d42730bb32d3b97defa745bb5e26c6322626dc26861f44`.
  The same QEMU setup passed UEFI, UID 1000 and Field Notes. A second boot
  verified the shipped module hash and exercised Prepare, Apply and Undo
  with an explicitly acknowledged conflict and two disposable branches.
- Host app checks used Python 3.14.10 and PySide6 6.12.0. They exercised Qt
  keyboard and mouse events on the specified backend with the external
  folder opener mocked. Physical boot, Secure Boot, manual external opening
  and native desktop or installation were outside this pass.

## Verification commands and evidence

- `python -m boughshift --version` reported `Boughshift 0.1.0`.
- `python -m unittest discover -s tests -v`,
  `QT_QPA_PLATFORM=offscreen python -m tools.check_desktop`, and
  `QT_QPA_PLATFORM=wayland python -m tools.check_desktop` exercised the host.
- The [native build procedure](../TESTING.md#native-build-and-uefi) ran with
  `JOBS=6` and the default `SOURCE_DATE_EPOCH=1795996800`.
- The temporary evidence root is `/tmp/boughshift-p00-t05.bFJzhZZJ`.
  `out/` and `combined-out/` hold the verified images, boot layouts,
  checksums and serial logs. The root holds both source patches and build logs.
- Bash syntax, Git whitespace and local Markdown link and task checks passed.

## Resumption

- P00-T06 requires the owner's reconciliation decision for PR #1, the
  workspace changes and the roadmap. P00-T07 awaits project licensing
  direction. P00-T08 depends on P00-T06.
- Start [P05-T02](../phases/05-workspace-engine.md#milestone-p05-m01--integrity-and-compatibility)
  with `python -m unittest discover -s tests -v -k recover`. Then isolate
  transaction interruption cases at the pending journal and Main-write
  boundaries. Use a disposable VM disk for real ENOSPC trials.
