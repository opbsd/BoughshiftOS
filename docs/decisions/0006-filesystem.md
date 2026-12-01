# ADR-006 · Filesystem and deployment layout

**Status** · Proposed.

## Context

The independent image lives in RAM. The installed system needs persistent
data and a recovery model compatible with deployment variants.

## Decision

Evaluate Btrfs as the default. Design an ext4 alternative when technically
ready. Define filesystem capabilities and deployment layout before assigning
snapshot semantics to product features.

## Alternatives

Btrfs subvolumes, ext4 with A/B deployments or volume-level snapshots,
and a deliberately scoped simpler single deployment for early bring-up.

## Rationale

Snapshots and reflinks may reduce cost, while ext4 support requires an
explicit approach to equivalent supported operations. User data and state
need recovery boundaries independent from kernel and package deployments.

## Consequences

Partitioning, mount ownership, data migrations, snapshot quotas,
backup documentation and boot metadata depend on the layout.

## Validation

Install to disposable virtual disks. Verify power-loss recovery, data
preservation, stale boot entry handling and filesystem-specific behavior.

## Related tasks

[Phase 03](../phases/03-installable-system.md) P03-T01 through P03-T04.
[Phase 08](../phases/08-system-branching.md) P08-T01 and P08-T02.
