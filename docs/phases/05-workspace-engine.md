# Phase 05 · Workspace Engine Hardening

**Status** · IN_PROGRESS\
**Scope** · Improve conflict handling, transaction integrity and scale.\
**Prerequisites** · Existing engine and tests, P00-T05 guard, disposable
projects and storage fixtures. Work can proceed before the native desktop.\
**Deliverables** · Recovery and concurrency tests, workspace schema policy,
supported metadata, conflict resolution and measured storage limits.

## Milestone P05-M01 · Integrity and compatibility

- **P05-T01 — VERIFIED.** Specify and implement
  [conflict acknowledgement](../FEATURES.md#acknowledging-a-conflict) in the
  engine. Prepare accepts an explicit, fresh acknowledgement for a selected
  regular-file path with a content conflict. Tests cover stale reviews,
  incompatible file types, deletion, subsequent edits, and Undo after a
  restart with two branches. Client integration remains in P05-T06.
- **P05-T02 — VERIFIED.** Exercise process exit at transaction boundaries,
  real ENOSPC on a disposable disk, concurrent clients of one or more stores,
  and an external edit during Apply. Clean up an unreferenced journal after
  a catalog write failure and serialize live Main writes. The
  [transaction checkpoint](../checkpoints/2026-12-01-transaction-recovery.md)
  records recovery behavior, the path protection plan and remaining limits.
- **P05-T03 — TODO.** Specify catalog and journal versions and migrations.
  Test older data, restart, interrupted migration and downgrade policy.
  Specify handling of transaction directories left before publication.
- **P05-T04 — TODO.** Define supported symlinks, special files, file/directory
  collisions, permissions, timestamps, ACLs, xattrs and hardlinks. Apply the
  path protection plan to reviewed operations and test explicit refusals.

## Milestone P05-M02 · Scale and integration

- **P05-T05 — TODO.** Measure large copied projects and disk estimates. Evaluate
  reflinks with verified fallback and separation under writes.
- **P05-T06 — TODO.** Exercise CLI and desktop/file manager integration against
  one engine contract. Expose explicit conflict acknowledgement for reviewed
  paths. Verify across restart and in the native desktop when P04-T03 is
  available. Depends on P05-T01 through P05-T05.

## Risks and exit gate

Recovery can encounter external edits or insufficient space. Keep the suite in
earlier CI phases as well. Exit when test evidence covers stale plans, exact
selection, supported metadata and old state, plus measured limits for realistic
projects and safe outcomes after restarts.
