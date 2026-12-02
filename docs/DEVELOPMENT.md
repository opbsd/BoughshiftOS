# Development

Start with [AGENTS.md](../AGENTS.md), then [STATUS.md](../STATUS.md). Keep
changes linked to a phase task and verify them against an exact revision.

## Host support

- **Linux application development.** Use Python 3.11+ and PySide6. This
  checkout was exercised on Arch with Python 3.14.10/PySide6 6.12.0 and in
  Ubuntu 24.04 CI with Python 3.12. Use KDE Wayland or another compatible
  compositor for real desktop checks and offscreen Qt for headless runs.
- **Native preview build.** Use an x86-64 Linux host with GCC, binutils and
  [documented build tools](../system/native/README.md). Ubuntu 24.04 and
  Arch have verified paths on the audited revision. OVMF and QEMU are
  needed to boot the resulting ISO. Record tool versions and overrides.
- **Windows and WSL.** Git enforces LF for text. For Linux-specific engine
  and build work, use WSL2 or an x86-64 Linux VM with a checkout on a Linux
  filesystem. These are development options pending qualification. Prefer a
  Linux VM or host for UEFI/Wayland testing when the WSL setup cannot provide
  them. The Windows env itself has no supported runtime or build claim.
- **Historical Arch path.** [The Arch package](../packaging/arch/README.md)
  snapshots a committed ref. [Archiso](../system/archiso/README.md) is a
  historical release process for a disposable Arch VM.

## Local setup

```sh
python -m venv .venv
.venv/bin/python -m pip install -e .
.venv/bin/python -m boughshift --version
.venv/bin/python -m unittest discover -s tests -v
QT_QPA_PLATFORM=offscreen .venv/bin/python -m tools.check_desktop
```

See [TESTING.md](TESTING.md) for state isolation, real desktop tests,
native builds and VM checks. Write code, UI, documentation and any authorized
commit messages in English.

## Repository layout

- `boughshift/` owns application UI, engine, file operations and sample.
- `tests/` and `tools/check_desktop.py` contain app checks.
- `system/native/` owns independent source, initramfs and system config.
  `tools/build_native.sh` and `tools/run_native_vm.py` build and verify it.
- `packaging/arch/` and `system/archiso/` contain historical packaging and
  live profiles. Future native recipes and installer belong in separate
  directories when their architecture is selected.
- `.github/workflows/checks.yml` runs app and native workflows.
- `docs/phases/`, `docs/decisions/`, and `docs/checkpoints/` own plans,
  decisions, and dated evidence.

Build, dist, Python caches, venvs and egg metadata are ignored by the repository.
Use temporary locations for user workspaces, disk images, diagnostics and
secrets. Check that they are excluded before sharing results.

## Git and handoff

Inspect active and remote refs and existing work. Read PR changes before
repeating fixes. Keep in-progress work and tests isolated from other checkouts.
During review, record precise PR head and checked merge tree. A new collaborator
can verify a revision with `git status --short --branch`, `git rev-parse HEAD`,
`git log -8 --oneline` and `git ls-remote --heads origin`.

Update STATUS and the phase after work. Update impacted issue and decision
records, and add a dated checkpoint for significant results or unfinished work.
Capture the exact code revision, validation commands, environment, outcomes,
missing checks and first unblocked next step. Publish verified changes through
the owner's standing workflow in [AGENTS.md](../AGENTS.md).
