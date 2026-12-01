# Phase 02 · Native Build Infrastructure and Package Ecosystem

**Status** · TODO\
**Scope** · Create Boughshift-owned package build and delivery infrastructure.\
**Prerequisites** · P01 toolchain and ABI evidence, source verification, and
disposable sysroots and guests.\
**Deliverables** · Recipes, metadata and repository format, signed test feed,
transaction history, recovery procedure, and bootstrap milestones.

## Milestone P02-M01 · Package and transaction contracts

- **P02-T01 — TODO.** Prototype two existing engine candidates using the same
  dependency, conflict, configuration and malicious-metadata fixtures.
  Compare their ownership and recovery models in ADR-005.
- **P02-T02 — TODO.** Define recipe inputs, package file ownership, dependency
  and version rules, builder isolation and provenance. Build two fixture
  packages in an isolated environment. Depends on P02-T01.
- **P02-T03 — TODO.** Define repository metadata, signature verification, trust
  root and key rotation. Reject tampered and expired metadata in a test feed.
  Depends on P02-T02.

## Milestone P02-M02 · Update and recovery

- **P02-T04 — TODO.** Verify installation, update and removal as coherent
  transactions across dependent packages. Cover failures, config conflicts,
  ownership overlap and interrupted writes. Depends on P02-T02 and P02-T03.
- **P02-T05 — TODO.** Connect transaction records to the update channel and
  exercise upgrade, recovery and replay of a previously signed state.
  Depends on P02-T04.
- **P02-T06 — TODO.** Build a package from source and rebuild part of the
  toolchain with the native stack. Publish which host dependencies remain.
  Depends on P02-T04 and the toolchain ADR.

## Risks and exit gate

Protect against signature bypass, stale metadata, path traversal, dependency
drift and transaction/database divergence. Exit when a clean guest can install,
update, remove and recover signed native packages, with verified logs.
