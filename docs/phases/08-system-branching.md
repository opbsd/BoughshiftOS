# Phase 08 · System Branching

**Status** · TODO\
**Scope** · Bootable system variants with coherent promotions and rollback.\
**Prerequisites** · P02 transactions, P03 storage and boot policy, and P07
managed history for audit integration.\
**Deliverables** · Deployment manifests, boot entries, shared-data policy,
promotion and recovery tests.

## Milestone P08-M01 · Safe deployments

- **P08-T01 — TODO.** Design snapshots, subvolumes and boot entries with
  separation of user data, configuration, service state and system content.
- **P08-T02 — TODO.** Boot a variant, stage a kernel/driver/package update, and
  promote or discard the variant. Test failed boot and rollback. Depends on P08-T01.
- **P08-T03 — TODO.** Compare variants and import one supported configuration
  through its backend. Verify ABI, dependencies and service state.
  Depends on P08-T02 and the applicable P06 backend.

## Risks and exit gate

Shared data schemas can change across deployments. Validate migrations and
rollback compatibility. Exit after a VM can boot, promote, discard and roll
back with user data preserved and coherent transaction state.
