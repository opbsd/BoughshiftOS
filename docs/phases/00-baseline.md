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
- **P00-T06 — VERIFIED.** The authorized route merged PR #1, then retargeted
  PR #2 to `main` and merged it after checking the exact resulting tree and
  passing CI. The merge commits preserve the review history. See the
  [internal baseline checkpoint](../checkpoints/2026-12-01-internal-baseline.md).
- **P00-T07 — BLOCKED.** MIT is selected for project-authored code and
  documentation. Confirm permission for the existing contributor work
  before adopting the terms. The preliminary inventory reviewed the
  notices for the four locked upstream components. Attribution and
  corresponding-source evidence remain open in [Phase 12](12-release-readiness.md).
- **P00-T08 — VERIFIED.** Freeze the [internal baseline](../checkpoints/2026-12-01-internal-baseline.md)
  after P00-T05 and P00-T06. The checkpoint records the exact integrated
  commit and tree, the independently booted ISO and the remaining issues.
  P00-T07 remains open while internal Phase 01 work proceeds.

## Risks and exit gate

The verified internal baseline and integrated review guard unlock Phase 01.
Native ISO reproducibility and public license adoption remain open. Keep
the release and tests linked to exact inputs. The remaining Phase 00 work
is the contributor permission and license disposition in P00-T07.
