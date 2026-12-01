# BoughshiftOS status

**Last updated** · 2026-12-01T14:00:48Z\
**Verified source** · `main` at frozen commit `93db178dc315911929b255d025270d3a5b12d9e7` and tree `3a46f2b871d289d749bdebd070c11e80b9716353`\
**Current phase** · [Phase 01 · Independent Core](docs/phases/01-independent-core.md)\
**Current milestone** · P01-M01 · Trace and reproduce the preview\
**Next actionable task** · P01-T01 · TODO\
**Last completed task** · P00-T08 · Freeze the internal baseline\
**Latest checkpoint** · [2026-12-01 · Integrated internal baseline](docs/checkpoints/2026-12-01-internal-baseline.md)

## Next actionable task

Start [P01-T01](docs/phases/01-independent-core.md#milestone-p01-m01--trace-and-reproduce-the-preview).
Archive the frozen commit into the test workspace. Build twice with separate
clean work and output directories, identical host tools and a fixed
`SOURCE_DATE_EPOCH`. Compare the kernel, initramfs, EFI and outer ISO with the
[reproducibility procedure](docs/TESTING.md#reproducibility). Recheck Git
and overlapping work first.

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
- Native ISO reproducibility remains open. Outer ISO directory timestamps
  were the first confirmed cause. Physical boot, Secure Boot, the native
  graphical desktop and installation remain unverified.

## Relevant decisions

- [ADR-001](docs/decisions/0001-independence.md) records the independent
  general-purpose distribution direction. The Arch image is a historical
  prototype.
- [ADR-002](docs/decisions/0002-libc.md) keeps the verified static musl preview
  while evaluating desktop glibc. The desktop ABI and other platform choices
  remain proposed in the [ADR index](docs/decisions/README.md).

## Latest test results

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
