# ADR-008 · Release model

**Status** · Proposed.

## Context

The project aims for up-to-date software and reliable recovery. The currently
published ISO is a historical Arch prerelease.

## Decision

Evaluate rolling packages with Stable and Testing channels. Consider
Experimental after capacity and user-facing guarantees are clear. Make
signed metadata, promotion gates and supported recovery part of the design.

## Alternatives

A time-based point release, one rolling channel, or rolling packages with
tested installation snapshots.

## Rationale

Testing can absorb compatibility changes before promotion, while tested
snapshots provide traceable recovery and installer inputs.

## Consequences

Multiple channels require promotion criteria, security backports or fast
updates, metadata expiry, key management and a tested recovery policy.

## Validation

Promote a signed release candidate, update a disposable installed system,
reject stale or invalid metadata and recover from a failed rollout.

## Related tasks

[Phase 02](../phases/02-package-ecosystem.md) P02-T03 and P02-T05.
[Phase 12](../phases/12-release-readiness.md) P12-T02 and P12-T03.
