# RootWeave status

**Engineering status as of** · 2026-12-04\
**Frozen internal baseline** · `main` commit `93db178dc315911929b255d025270d3a5b12d9e7` and tree `3a46f2b871d289d749bdebd070c11e80b9716353`\
**Current phase** · [Phase 01 · Independent Core](docs/phases/01-independent-core.md)\
**Current milestone** · P01-M02 · Core decisions and console\
**Next actionable task** · P01-T06 · IN_PROGRESS\
**Last completed task** · P01-T05 · Evaluate an isolated bootstrap toolchain\
**Latest engineering checkpoint** · [2026-12-04 · Source-built Firefox ABI trial](docs/checkpoints/2026-12-04-firefox-source.md)\
**Latest documentation checkpoint** · [2026-12-02 · RootWeave naming and rollout](docs/checkpoints/2026-12-02-rootweave-rename.md)

## Next actionable task

Continue P01-T06 with the [desktop ABI matrix](docs/decisions/0002-libc.md#validation).
The [source-built Firefox comparison](docs/checkpoints/2026-12-04-firefox-source.md#browser-and-guest-evidence)
passed the offline guest probe on the Bootlin glibc sysroot. Start the
next application gate by locking a separate upstream x86-64 binary and
inspecting its ELF and runtime library requirements before running it
in the offline guest.

P05-T03 remains the next task on the workspace track. Start with
`python -m unittest discover -s tests -v -k recorded_branch` and inventory
the persisted catalog and transaction fields in `Store`.

## Integration and open gates

- The distribution and workspace tools use the RootWeave name. The
  [rename checkpoint](docs/checkpoints/2026-12-02-rootweave-rename.md)
  records the affected interfaces and verification.
- [PR #1](https://github.com/opbsd/RootWeave/pull/1) and
  [PR #2](https://github.com/opbsd/RootWeave/pull/2) are merged into
  `main`. P00-T06 and the internal freeze in P00-T08 are verified.
- P01-T02 and P01-T03 are integrated through
  [PR #5](https://github.com/opbsd/RootWeave/pull/5) and
  [PR #6](https://github.com/opbsd/RootWeave/pull/6). The build provenance
  work starts from their combined tree at `24ead1f`.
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
- [ADR-003](docs/decisions/0003-toolchain.md) accepts a pinned x86-64
  bootstrap environment and defines the distinct sysroots for ABI trials.

## Latest test results

- The P01-T06 [source Firefox checkpoint](docs/checkpoints/2026-12-04-firefox-source.md)
  records the locked source and development dependencies, final linker
  correction, observed ABI requirements and a 320×200 local screenshot
  from the source-built browser as UID 1000 in the offline guest.
- The P01-T06 [Firefox checkpoint](docs/checkpoints/2026-12-04-firefox.md)
  records the signed upstream ESR archive, glibc and GTK dependency
  resolution, matching offline overlays and a local page rendered as
  UID 1000 in the offline UEFI guest.
- The P01-T06 [PySide6 checkpoint](docs/checkpoints/2026-12-03-pyside6.md)
  records the source-built dynamic CPython, the private Qt runtime and a
  mapped PySide6 raster window in the offline UEFI guest.
- The P01-T06 [Qt and Wayland checkpoint](docs/checkpoints/2026-12-03-qt-wayland.md)
  records the reproducible Qt and Weston overlay and the mapped shared-memory
  surface in the offline UEFI guest.
- The P01-T06 [ABI probe checkpoint](docs/checkpoints/2026-12-03-desktop-abi-probes.md)
  records the staged glibc and GCC runtime, required ELF symbol versions,
  clean-build comparison and offline guest execution.
- P01-T05 built the static sysroot, C probe and BusyBox twice from
  verified inputs in the pinned build environment. The payloads matched
  byte for byte, and both executables ran as UID 1000 in the offline
  UEFI guest. See the [bootstrap checkpoint](docs/checkpoints/2026-12-02-bootstrap-toolchain.md).
- P01-T04 independently verified the native manifest and exercised rejection
  and repair with a disposable source cache. The clean and warm builds
  reproduced the preceding Arch ISO, and the clean ISO passed UEFI, UID 1000
  and Field Notes. The [provenance checkpoint](docs/checkpoints/2026-12-02-native-provenance.md)
  records signature and published-byte checks for all seven inputs.
- P01-T03 cold and warm runs matched at every image stage on Arch. A
  changed musl patch rebuilt the tree and booted. Killing a subsequent
  warm run caused the retry to rebuild from the download cache and
  reproduce the changed-input ISO. Both input sets passed UEFI, UID 1000
  and Field Notes. See the [build tree checkpoint](docs/checkpoints/2026-12-01-native-build-tree.md).
- Two clean builds of the P01-T02 candidate matched at all four stages on
  Ubuntu 24.04 WSL. Both passed their checksums and the QEMU/KVM/OVMF
  UID 1000 Field Notes check. A longer-path, UID/GID 1001, 12-job,
  `TZ=Europe/Rome` build of the final candidate also matched and booted. The
  ISOs of both [PR #5](https://github.com/opbsd/RootWeave/pull/5) CI runs
  equal them byte for byte. Engine tests passed (27). See the
  [normalization checkpoint](docs/checkpoints/2026-12-01-native-normalization.md).
- Two clean builds from the frozen source passed their ISO checksums and
  the QEMU/OVMF UEFI and UID 1000 Field Notes check. Kernel, initramfs,
  EFI and ISO digests differed. The
  [comparison checkpoint](docs/checkpoints/2026-12-01-native-reproducibility.md)
  records each hash and the controls that isolated the differences.
- The frozen tree passed 27 engine tests and 4 desktop checks each on
  offscreen Qt and KDE/Wayland. The
  [post-retarget workflow](https://github.com/opbsd/RootWeave/actions/runs/46661108360)
  passed the engine, desktop, native image and UEFI checks.
- A downloaded ISO from the same tree passed checksum verification and an
  independent QEMU/OVMF Field Notes run as UID 1000.
- The [transaction checkpoint](docs/checkpoints/2026-12-01-transaction-recovery.md)
  records real ENOSPC for the catalog and Main on a disposable ext4 VM disk.
  The [baseline audit](docs/checkpoints/2026-12-01-baseline-reconciliation.md)
  retains the prior candidate and historical Arch package evidence.
