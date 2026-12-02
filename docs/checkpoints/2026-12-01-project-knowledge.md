# 2026-12-01 · Project knowledge and future scope

[Current status](../../STATUS.md) · [Engineering checkpoint](2026-12-01-native-reproducibility.md) · [Roadmap](../../ROADMAP.md)

## Source and coordination

The documentation worktree is on `codex/project-knowledge` at base
`ef7368992a574cdecba01a9437bb2f7a6cb16514`. That revision is the head of
[PR #3](https://github.com/opbsd/RootWeave/pull/3), the only open PR
at the remote check. Its base branch, `main`, pointed to
`24c87c3ce9be6effc5f55adbd3ea252a6f32af76`. PR #3 records P01-T01
evidence and the next core task. The documentation delta was first verified
in an isolated worktree. The original checkout stays available for PR #3.

## Recorded scope

- [AGENTS.md](../../AGENTS.md) defines repository-first resumption and handoff.
  [CLAUDE.md](../../CLAUDE.md) imports that file. [README.md](../../README.md)
  links the contributor entry point and describes the existing stale deletion
  guard.
- [VISION.md](../../VISION.md), [ROADMAP.md](../../ROADMAP.md) and
  [ARCHITECTURE.md](../ARCHITECTURE.md) link the common-base design.
  [PROFILES.md](../PROFILES.md) owns profile requirements and feasibility gates.
  Balanced is the primary configuration. RootWeave was proposed and [later adopted](2026-12-02-rootweave-rename.md).
- [FEATURES.md](../FEATURES.md) retains its capability specifications.
  [IDEAS.md](../IDEAS.md) maps requested names to planned capability scope or
  records new scope for evaluation. Configuration Lab, Permission Studio,
  Configuration Portability and System Explain remain searchable under their
  successor entries. Automation Engine retains its own entry.
- [STATUS.md](../../STATUS.md) links this handoff separately from engineering
  evidence. [Phase 01](../phases/01-independent-core.md) links later scope
  without changing task states, dependencies or gates.

## Verification

- Checked 305 internal link destinations across 51 Markdown files, 15 idea IDs,
  five profile IDs and the five former backlog names. Git whitespace validation
  passed and the delta contains only Markdown.
- In a temporary clone with the local documentation delta applied, a cleared
  environment and user and system Git configuration disabled, followed the
  repository entry points to recover the frozen commit and tree, Phase 01,
  P01-T02 as TODO and the separate P05-T03 workspace handoff. Compared Phase 01
  with the base to confirm its scope, tasks, dependencies and gate. Inspected
  the builder and existing test to confirm the documented entry points.
  Checked live remote refs and open PR metadata independently.
- All 27 workspace engine tests passed with
  `python -m unittest discover -s tests -v`. The Claude Code import follows
  its documented syntax and resolves to the local AGENTS file. The Claude Code
  CLI was unavailable for a runtime check.
- Native build, VM, desktop and physical checks were outside this
  documentation pass.

## Remaining decisions and resumption

Profile schema and precedence, installer integration, update and recovery
contracts, supported hardware and policy scope, and any future name change
remain open. The idea and profile records own their individual decision gates.

After checking live refs, PRs and overlapping work, use the
[engineering handoff](2026-12-01-native-reproducibility.md#handoff) for
P01-T02. Start by applying the fixed-payload xorriso normalization options to
an isolated copy of the builder invocation. The workspace-track handoff for
P05-T03 remains linked from [STATUS.md](../../STATUS.md#next-actionable-task).
