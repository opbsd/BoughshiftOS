# Phase 00 · Baseline Reconciliation and Stabilization

**Status** · IN_PROGRESS\
**Scope** · Establish the candidate revision, document evidence and preserve existing work.\
**Prerequisites** · A local checkout, access to the relevant GitHub metadata, and disposable test locations.\
**Deliverables** · [Audit checkpoint](../checkpoints/2026-12-01-baseline-reconciliation.md),
[issue list](../KNOWN_ISSUES.md), [current status](../../STATUS.md), and a recorded
owner decision on the reconciliation route. The historical Arch prerelease remains linked.

## Milestone P00-M01 · Audit and document the candidate

- **P00-T01 — VERIFIED.** Inventory Git, remote refs, files, ignored paths, release,
  and technical baseline. Acceptance requires exact revisions and separate
  observations for the historical and independent previews.
- **P00-T02 — VERIFIED.** Review PR #1 and match its diff and CI to its exact
  head and GitHub merge tree. Record compatibility checks, risks and the local
  recommendation. Depends on P00-T01.
- **P00-T03 — VERIFIED.** Run the engine and offscreen and Wayland desktop
  workflows, and independently boot a checksum-verified native CI artifact.
  Record local build and historical packaging outcomes separately. Depends on P00-T01.
- **P00-T04 — VERIFIED.** Establish the vision, operator handoff, phase plans,
  ADRs and linked issue register. Validate links, IDs, statuses and the
  documentation-only scope. Depends on P00-T01 through P00-T03.

## Milestone P00-M02 · Protect the baseline and reconcile it

- **P00-T05 — VERIFIED.** Fix [BSH-021](../KNOWN_ISSUES.md#bsh-021) in
  `Store.apply`. A directory at a selected deletion path in Branch or Trial
  raises `StaleTrialError` before a transaction starts. Regressions compare
  Main, the catalog and the branch baseline. Ordinary deletions and unrelated
  Trial output still pass. The engine, offscreen, Wayland and native UEFI
  Field Notes checks passed on the revised source. See the
  [verification checkpoint](../checkpoints/2026-12-01-workspace-guards.md).
- **P00-T06 — BLOCKED.** The owner chooses how to integrate PR #1, the guard
  from P00-T05 and the roadmap work. Recheck base/head and changes before using
  the approved route. Acceptance is a traceable candidate on the approved ref
  with the required checks passing. Remote mutations require explicit authority.
- **P00-T07 — BLOCKED.** Present project licensing options and independently
  audit upstream distribution obligations. The owner selects the project's
  license and confirms authority over contributions before adding terms.
  Depends on P00-T01. Scope and unresolved release obligations also belong
  in [Phase 12](12-release-readiness.md).
- **P00-T08 — TODO.** Freeze the internal baseline after P00-T05 and P00-T06.
  Record the exact Git tree, verified artifacts and evidence, and resolve or
  explicitly carry any outstanding issues. P00-T07 can remain open for
  internal work. Public release follows the Phase 12 license gate.

## Risks and exit gate

Remote refs may drift. PR CI tests the synthetic merge commit. Native ISO
reproducibility remains open, and the verified workspace guard awaits
integration. Keep the release and tests linked to exact inputs. This phase
exits when the owner-approved baseline is traceable, concurrent work is
reconciled, the review guard passes, and the audit and license disposition
are recorded.
