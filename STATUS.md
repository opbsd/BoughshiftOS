# BoughshiftOS status

**Engineering status as of** · 2026-12-01T20:58:00Z\
**Verified build source** · Frozen `main` commit `93db178dc315911929b255d025270d3a5b12d9e7` and tree `3a46f2b871d289d749bdebd070c11e80b9716353`\
**Current phase** · [Phase 01 · Independent Core](docs/phases/01-independent-core.md)\
**Current milestone** · P01-M01 · Trace and reproduce the preview\
**Next actionable task** · P01-T03 · TODO\
**Last completed task** · P01-T02 · Normalize the native build (awaiting integration)\
**Latest engineering checkpoint** · [2026-12-01 · Native build normalization](docs/checkpoints/2026-12-01-native-normalization.md)\
**Latest documentation checkpoint** · [2026-12-01 · Project knowledge and future scope](docs/checkpoints/2026-12-01-project-knowledge.md)

## Next actionable task

P01-T02 is on `shonnino/p01-t02-reproducibility` at base
`65e6658a141cfa809997217f9374b871af6f0129` and awaits review and merge by the
owner. The tested builder is `tools/build_native.sh` blob `57f166fb`.

Start
[P01-T03](docs/phases/01-independent-core.md#milestone-p01-m01--trace-and-reproduce-the-preview)
with an isolated cold, warm and changed-input build. The stale CPython
Makefile case is recorded in the checkpoint. Recheck Git and overlapping
work first.

P05-T03 remains the next task on the workspace track. Start with
`python -m unittest discover -s tests -v -k recorded_branch` and inventory
the persisted catalog and transaction fields in `Store`.

## Integration and open gates

- [PR #1](https://github.com/opbsd/BoughshiftOS/pull/1) and
  [PR #2](https://github.com/opbsd/BoughshiftOS/pull/2) are merged into
  `main`. P00-T06 and the internal freeze in P00-T08 are verified.
- MIT is selected for the original project code and documentation.
  Adoption awaits authority for the existing contributor work in P00-T07.
  P12-T01 tracks upstream attribution and source distribution obligations.
- The native image was reproducible across clean builds on one Ubuntu
  24.04 WSL host and the Ubuntu 24.04 CI runner, with the same GCC 13.3.0.
  Other toolchains remain open. Physical boot,
  Secure Boot, the native graphical desktop and installation remain
  unverified.

## Relevant decisions

- [ADR-001](docs/decisions/0001-independence.md) records the independent
  general-purpose distribution direction. The Arch image is a historical
  prototype.
- [ADR-002](docs/decisions/0002-libc.md) keeps the verified static musl preview
  while evaluating desktop glibc. The desktop ABI and other platform choices
  remain proposed in the [ADR index](docs/decisions/README.md).

## Latest test results

- Two clean builds of the P01-T02 candidate matched at all four stages on
  Ubuntu 24.04 WSL. Both passed their checksums and the QEMU/KVM/OVMF
  UID 1000 Field Notes check. A longer-path, UID/GID 1001, 12-job,
  `TZ=Europe/Rome` build of the final candidate also matched and booted. The
  ISOs of both [PR #5](https://github.com/opbsd/BoughshiftOS/pull/5) CI runs
  equal them byte for byte. Engine tests passed (27). See the
  [normalization checkpoint](docs/checkpoints/2026-12-01-native-normalization.md).
- Two clean builds from the frozen source passed their ISO checksums and
  the QEMU/OVMF UEFI and UID 1000 Field Notes check. Kernel, initramfs,
  EFI and ISO digests differed. The
  [comparison checkpoint](docs/checkpoints/2026-12-01-native-reproducibility.md)
  records each hash and the controls that isolated the differences.
- The frozen tree passed 27 engine tests and 4 desktop checks each on
  offscreen Qt and KDE/Wayland. The
  [post-retarget workflow](https://github.com/opbsd/BoughshiftOS/actions/runs/46661108360)
  passed the engine, desktop, native image and UEFI checks.
- A downloaded ISO from the same tree passed checksum verification and an
  independent QEMU/OVMF Field Notes run as UID 1000.
- The [transaction checkpoint](docs/checkpoints/2026-12-01-transaction-recovery.md)
  records real ENOSPC for the catalog and Main on a disposable ext4 VM disk.
  The [baseline audit](docs/checkpoints/2026-12-01-baseline-reconciliation.md)
  retains the prior candidate and historical Arch package evidence.
