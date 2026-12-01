# Working on BoughshiftOS

BoughshiftOS is an independent, general-purpose Linux distribution for user
control, customization, transparency, modularity, and reversible experimentation.
[Integration Trials](docs/FEATURES.md#integration-trials) are a core workspace
feature. A Trial must contain current Main plus the selected Branch changes.
Apply must change only the reviewed paths.

## Resume

1. Read [STATUS.md](STATUS.md). Check Git status, active branch, HEAD, recent
   commits, and relevant remote branches and PRs. Preserve existing work.
2. Read [VISION.md](VISION.md), the relevant [ROADMAP.md](ROADMAP.md) sections,
   the current phase file, and the latest checkpoint linked from STATUS.
3. Read related [decisions](docs/decisions/README.md),
   [issues](docs/KNOWN_ISSUES.md), and the actual source and tests. Reconcile
   discrepancies before relying on documentation.
4. Start with the first unblocked task in STATUS. Confirm its dependencies and
   check existing branches, PRs or handoffs for overlapping work.

## Work

- Write code, UI strings, commits, and project documentation in English. Speak
  to the owner in Italian unless requested otherwise.
- Work on one task or a coherent group. Keep changes small, reversible and
  within scope. Record decisions, failures and regressions as they appear.
  Keep blocked work open with its dependency and avoid overlapping changes.
- Follow the [desktop design brief](ROADMAP.md#desktop-design-brief) for GUI
  work. Exercise real keyboard and mouse workflows with native controls.
- Use [TESTING.md](docs/TESTING.md). Use disposable workspaces and VM disks for
  destructive cases. Protect user data and secrets, and use minimum privilege.
- Apply owner direction, vision, accepted ADRs, integrity invariants, the
  roadmap, and current tasks in that order. Escalate material conflicts with
  the owner. Obtain explicit authority for commits, pushes, merges, PR closure,
  licensing decisions, and irreversible project changes.

## Hand off

Update STATUS and the current phase. Update the roadmap, issues and ADRs when
their contents change. Add a dated checkpoint after a milestone, a significant
decision, or an unfinished handoff. Record affected files, rationale, exact
revision, results including failures and skipped checks, remaining work, and
the first executable next step. Use TODO, IN_PROGRESS, IMPLEMENTED, VERIFIED,
BLOCKED, or DEFERRED for tasks. VERIFIED requires recorded evidence.
