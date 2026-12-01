# ADR-001 · Distribution independence

**Status** · Accepted, 2026-12-01.

## Context

The first Plasma ISO was an Arch-based workflow prototype. The owner selected
an independent, general-purpose Linux distribution.

## Decision

Boughshift owns its build graph, system configuration, package repositories,
updates and releases. Reuse appropriate upstream open-source components. A
Linux distribution may provide build-host tools.

## Alternatives

An Arch-based distribution would shorten early desktop integration. Existing
distribution bases or an LFS build path were considered during prototyping.
A kernel written from scratch would greatly expand compatibility work.

## Rationale

Owning the distribution policy enables independent defaults, package trust,
release cadence and replaceable components. Mature upstream components retain
compatibility and shared maintenance.

## Consequences

The team owns bootstrap, ABI, security updates, packaging and qualification.
The Arch prerelease remains a historical reference.

## Validation

The independent locked-source UEFI guest passes Field Notes. Later phases
must verify the packaging, desktop and release portions of this direction.

## Related tasks

[Phase 00](../phases/00-baseline.md) P00-T01 and P00-T08.
[Phase 01](../phases/01-independent-core.md) P01-T09.
