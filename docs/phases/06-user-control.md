# Phase 06 · Advanced User Control

**Status** · TODO\
**Scope** · Build shared settings backends, Control Center and Profiles.\
**Prerequisites** · P03 persistence and authorization, P04 for GUI work, and
ADR-009 privilege contract.\
**Deliverables** · Typed configuration schema, reusable plans with rollback,
GUI/CLI/text integration and signed or reviewable profile imports.

## Milestone P06-M01 · Managed settings

- **P06-T01 — TODO.** Specify plans with affected files, units, privileges,
  risks and reversal. Test dry-run and unauthorized operations.
- **P06-T02 — TODO.** Implement one reversible backend and expose it in the
  CLI and native GUI. Verify equivalent changes and failure recovery.
  Depends on P06-T01.
- **P06-T03 — TODO.** Add validation, preview, export and rollback for a small
  set of measured profile settings. Verify round trips and conflicting or
  unsupported settings. Depends on P06-T02.

## Risks and exit gate

Configuration changed outside the backend can become stale. Reject stale plans
and preserve unknown settings. Exit when a regular user can preview,
authorize, inspect and undo a supported GUI/CLI operation and profile change.
