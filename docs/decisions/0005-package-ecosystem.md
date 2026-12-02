# ADR-005 · Package ecosystem

**Status** · Proposed.

## Context

Repository ownership and transactional integrity are core distribution goals.
The preview has neither a native package manager nor a repository.

## Decision

Compare mature engines in a disposable fixture before choosing how to implement
the proposed rootweave-pkg frontend and RootWeave-owned package infrastructure.

## Alternatives

Evaluate reuse of libalpm/pacman, RPM with a dependency solver, and a
deployment-oriented model. Consider a new engine only with a documented gap,
security design and maintenance owner.

## Rationale

Independent repositories and policy can use upstream engines. Configuration
handling, image transactions, external file changes and signature trust matter
as much as package download and extraction.

## Consequences

Package identity, format, ABI, solver, transaction/recovery and trust policy
are long-lived choices. Frontend and tooling must preserve these contracts.

## Validation

Test upgrades, dependencies, conflicts, file ownership, local configuration,
signature and metadata rejection, interrupted transactions and rollback
with the same fixture on each candidate.

## Related tasks

[Phase 02](../phases/02-package-ecosystem.md) P02-T01 through P02-T05.
