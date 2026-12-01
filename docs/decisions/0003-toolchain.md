# ADR-003 · Toolchain and self-hosting

**Status** · Proposed.

## Context

The preview uses host GCC/binutils and a musl wrapper. Host versions and
environment can change outputs.

## Decision

Describe a pinned bootstrap host and isolated target sysroot. Evaluate a
staged cross-toolchain and use native rebuilds as milestones toward self-hosting.

## Alternatives

Continue relying on host GCC, use a packaged cross-toolchain as bootstrap, or
build GCC/binutils and/or LLVM from locked sources.

## Rationale

A defined target and provenance allow ABI trials, repeatability and a measured
reduction in host dependencies. Reusing established compilers limits scope.

## Consequences

Track seed binaries, compiler, linker, bootstrap recipes, target tuples,
headers and build flags. Distinct supported ABIs require distinct sysroots.

## Validation

Rebuild an initial component from two clean pinned environments. Confirm
runtime dependencies belong to the target, and then rebuild a native
component using the bootstrapped toolchain.

## Related tasks

[Phase 01](../phases/01-independent-core.md) P01-T04 through P01-T06.
[Phase 02](../phases/02-package-ecosystem.md) P02-T06.
