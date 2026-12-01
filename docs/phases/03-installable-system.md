# Phase 03 · Persistent and Installable System

**Status** · TODO\
**Scope** · Provide persistent storage, install, boot and recovery.\
**Prerequisites** · P01 core and P02 native transactions for installed updates.
Use a blank disposable virtual disk and an unprivileged user fixture.\
**Deliverables** · Disk and mount layout, installer configuration, user and
privilege policy, recovery steps and repeatable VM tests.

## Milestone P03-M01 · Installed boot

- **P03-T01 — TODO.** Compare Btrfs and ext4 and record system, configuration,
  service state and user data boundaries in ADR-006.
- **P03-T02 — TODO.** Define UEFI disk boot, failure recovery and boot-entry
  ownership. Verify a manually assembled disposable disk. Depends on P03-T01.
- **P03-T03 — TODO.** Add a minimal installer using an evaluated foundation.
  Verify explicit target selection, ordinary user creation, settings and
  failure reporting. Depends on P03-T02.

## Milestone P03-M02 · Persistent updates

- **P03-T04 — TODO.** Reboot after ISO removal. Update, interrupt a later
  update, recover and verify project and personal data. Depends on P03-T03
  and P02-T05.

## Risks and exit gate

Disk selection and rollback can destroy data when boundaries are wrong. Use
only disposable targets for testing. Exit when installation, ISO removal,
installed boot, signed update and recovery preserve the seeded state.
