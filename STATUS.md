# BoughshiftOS status

**Last updated** · 2026-12-01T13:26:02Z\
**Branch at verification** · `project-roadmap` (local)\
**Verified source** · `ba9d854cf3658c647287941c1963084119b94902` with the local engine and test changes recorded in the checkpoint\
**Current phase** · [Phase 00 · Baseline Reconciliation and Stabilization](docs/phases/00-baseline.md)\
**Current milestone** · P00-M02 · Protect the baseline and reconcile it\
**Current phase task** · P00-T06 · BLOCKED\
**Next actionable task** · P05-T02 · TODO\
**Last completed tasks** · P00-T05 · Stale deletion guard and P05-T01 · Engine conflict acknowledgement\
**Latest checkpoint** · [2026-12-01 · Workspace guards and conflict acknowledgement](docs/checkpoints/2026-12-01-workspace-guards.md)

## Next actionable task

Continue [P05-T02](docs/phases/05-workspace-engine.md#milestone-p05-m01--integrity-and-compatibility).
Start with `python -m unittest discover -s tests -v -k recover` and map the
pending journal and Main-write boundaries in `Store._integrate` before
adding interruption cases. Use a disposable project for failure injection
and a bounded VM disk for real ENOSPC. Recheck Git and overlapping work first.

## Pending PRs and blockers

- [PR #1](https://github.com/opbsd/BoughshiftOS/pull/1) is open and mergeable.
  The candidate equals `origin/native-verification`, 11 commits ahead of
  `origin/main` at `ba417f0aeae65c025db4e24870539ad375ee4d2d`. P00-T06
  waits for the owner's reconciliation decision on PR #1, the workspace
  fixes and the roadmap. P00-T08 depends on that decision and integration.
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

- P00-T05 passed 18 engine tests and 4 desktop checks each on offscreen
  Qt and KDE/Wayland. Its clean native ISO passed checksum, UEFI boot and
  Field Notes as UID 1000. Both stale-deletion cases also passed in the guest.
- The combined P00-T05 and P05-T01 source passed 21 engine tests and 4
  desktop checks on each Qt backend. The first combined Wayland run lost
  focus in the long-path test. An isolated rerun passed all four checks.
  The combined ISO passed checksum, UEFI Field Notes and a two-branch
  conflict acknowledgement and Undo probe in the guest.
- Public Main, the PR candidate, its CI and the historical Arch package are
  covered by the [baseline audit](docs/checkpoints/2026-12-01-baseline-reconciliation.md).
  Physical boot, Secure Boot and native desktop or installation remain
  unverified. P05-T06 tracks conflict acknowledgement in clients.

## Review branch

`codex/workspace-hardening` carries the engine, tests and roadmap above the
`native-verification` candidate. The checkpoint identifies each tested source
snapshot and its evidence. PR #1 and public `main` still point to the
revisions from the baseline audit.
