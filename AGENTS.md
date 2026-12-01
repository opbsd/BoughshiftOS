# Working on BoughshiftOS

BoughshiftOS is an independent, general-purpose Linux distribution for user
control, customization, transparency, modularity, and reversible experimentation.
[Integration Trials](docs/FEATURES.md#integration-trials) are a core workspace
feature. A Trial must contain current Main plus the selected Branch changes.
Apply must change only the reviewed paths.

## Resume

The repository and its Git history are the authoritative project record.
Begin here in every session, regardless of agent, model, account, or chat history.

1. Inspect local Git state with `git status --short --branch`,
   `git rev-parse HEAD`, `git log -8 --oneline` and `git branch -avv`.
   Inspect the configured remote and its current refs with `git remote -v`
   and, for the `origin` remote, `git ls-remote --heads origin`.
2. Read [STATUS.md](STATUS.md) and identify the active phase, task, exact
   revision and relevant branches and PRs. Read open PRs and their diffs
   through the remote host. On GitHub, `gh pr list --state open` and
   `gh pr diff <number>` are options. If the remote is unavailable, record
   which refs or PRs could not be checked and limit work to verifiably
   independent scope.
3. Read [VISION.md](VISION.md), the relevant [roadmap](ROADMAP.md),
   [feature specifications](docs/FEATURES.md), and [idea catalog](docs/IDEAS.md).
   Read area-specific requirements such as [profiles](docs/PROFILES.md)
   when relevant.
4. Read the current phase, related [ADRs](docs/decisions/README.md),
   [known issues](docs/KNOWN_ISSUES.md) and the recent checkpoints linked
   from STATUS or the task. Use earlier history to resolve discrepancies.
5. Compare the records with actual source, configuration and tests at
   the identified revision. Treat claims without evidence as unverified.
6. Confirm dependencies and choose the first unblocked task within the
   authorized scope that does not overlap another branch, worktree, PR or
   documented handoff. Preserve existing work and isolate changes as needed.
7. Work within the owner's authorization. Idea entries record intent and
   evaluation gates. Implementation requires explicit scope and scheduling.
8. Update the owning records and record evidence as described below after
   significant work.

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
  the owner. The owner authorizes publishing completed and verified project
  changes on GitHub. Commit and push them, review the pull request diff against
  its target branch, and merge when integration is needed and the checks pass.
  Obtain separate authority to close a pull request without merging, make
  licensing decisions, or perform irreversible project changes beyond that
  workflow.

## Hand off

Update STATUS and the current phase with relevant progress. Record significant
changes to vision, features, technical decisions or schedule in the owning
repository document, even when the discussion occurred in chat. Link to that
record from other documents. Record decisions and rationale found only in a
PR or chat before relying on them for future work. Add a dated checkpoint
after a milestone, a significant decision, or an unfinished handoff. Record affected files, rationale, exact
revision, results including failures and skipped checks, remaining work, and
the first executable next step. Use TODO, IN_PROGRESS, IMPLEMENTED, VERIFIED,
BLOCKED, or DEFERRED for tasks. VERIFIED requires recorded evidence.
