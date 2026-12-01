# ADR-009 · Privilege separation

**Status** · Proposed.

## Context

The app already runs as the normal user. Future settings, packages and
system deployments need scoped administrator operations.

## Decision

Propose unprivileged GUI and CLI with narrowly scoped backend actions.
Evaluate polkit or equivalent policy and an authenticated IPC transport.
Make action schemas explicit and recheck plans in the privileged backend.

## Alternatives

Install privileged commands for isolated operations, use a system service
with action-specific authorization, or use existing system APIs where they
already provide the right contract. A GUI running as root has broad authority.

## Rationale

A narrow interface reduces privilege exposure and allows consistent plans,
authorization, auditing and recovery across clients.

## Consequences

Validate paths, identities, option allowlists, concurrency and ownership.
Keep privileged logging and diagnostics scoped and preserve recovery data
with suitable permissions.

## Validation

Verify denied requests, stale plans, allowed operations, interruptions,
backend restart, and useful redacted diagnostics in a disposable system.

## Related tasks

[Phase 06](../phases/06-user-control.md) P06-T01 and P06-T02.
[Phase 09](../phases/09-inspector-security.md) P09-T01 and P09-T03.
