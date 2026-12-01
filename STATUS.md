# BoughshiftOS status

**Last updated** · 2026-12-01T13:36:58Z\
**Branch at verification** · `codex/workspace-hardening`\
**Verified source** · `dbe49597a48a220dc724925956ad0ac82c605e1a` with the P05-T02 engine and test patch recorded in the checkpoint\
**Current phase** · [Phase 00 · Baseline Reconciliation and Stabilization](docs/phases/00-baseline.md)\
**Current milestone** · P00-M02 · Protect the baseline and reconcile it\
**Current phase task** · P00-T06 · BLOCKED\
**Next actionable task** · P05-T03 · TODO\
**Last completed task** · P05-T02 · Workspace transaction recovery\
**Latest checkpoint** · [2026-12-01 · Workspace transaction recovery](docs/checkpoints/2026-12-01-transaction-recovery.md)

## Next actionable task

Continue [P05-T03](docs/phases/05-workspace-engine.md#milestone-p05-m01--integrity-and-compatibility).
Start with `python -m unittest discover -s tests -v -k recorded_branch` and
inventory the persisted catalog and transaction fields in `Store`. Preserve
an exact legacy fixture before choosing a format version and an interrupted
migration and downgrade policy. Recheck Git and overlapping work first.

## Pending PRs and blockers

- [PR #1](https://github.com/opbsd/BoughshiftOS/pull/1) is open and mergeable.
  The candidate equals `origin/native-verification`, 11 commits ahead of
  `origin/main` at `ba417f0aeae65c025db4e24870539ad375ee4d2d`. P00-T06
  waits for the owner's integration decision. The verified workspace changes
  and roadmap are published in draft [PR #2](https://github.com/opbsd/BoughshiftOS/pull/2)
  against `native-verification`. P00-T08 depends on baseline integration.
- The project license is unspecified. P00-T07 awaits owner selection and
  P12-T01 tracks upstream distribution obligations.
- The native ISO is not bit-for-bit reproducible. The first confirmed cause
  is outer ISO directory timestamps. Phase 01 owns the fix and further
  tests. Native graphical runtime, packages and installer are upcoming phases.

## Relevant decisions

- [ADR-001](docs/decisions/0001-independence.md) records the approved
  independent general-purpose distribution direction. The Arch image is a
  historical prototype.
- [ADR-002](docs/decisions/0002-libc.md) keeps the verified static musl
  preview while evaluating desktop glibc. The desktop ABI and other
  platform choices remain proposed in the [ADR index](docs/decisions/README.md).

## Latest test results

- P05-T02 passed 27 engine tests and 4 desktop checks each on offscreen Qt
  and KDE/Wayland. A disposable ext4 VM disk reproduced real ENOSPC during
  catalog publication and Main writes. Both scenarios passed after the fix.
  The checked native ISO also passed UEFI Field Notes as UID 1000.
- The [guard and conflict checkpoint](docs/checkpoints/2026-12-01-workspace-guards.md)
  records the P00-T05 and P05-T01 engine, desktop and native guest checks.
- Public Main, the PR candidate, its CI and the historical Arch package are
  covered by the [baseline audit](docs/checkpoints/2026-12-01-baseline-reconciliation.md).
  Physical boot, Secure Boot and native desktop or installation remain
  unverified. P05-T06 tracks conflict acknowledgement in clients.

## Review branch

[PR #2](https://github.com/opbsd/BoughshiftOS/pull/2) carries the engine,
tests and roadmap above the `native-verification` candidate. The checkpoint
identifies each tested source snapshot and its evidence. PR #1 and public
`main` still point to the revisions from the baseline audit.
