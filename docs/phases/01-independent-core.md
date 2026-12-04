# Phase 01 · Independent Core

**Status** · IN_PROGRESS\
**Scope** · Consolidate the source-built x86-64 serial preview.\
**Prerequisites** · The [P00-T08 internal baseline](../checkpoints/2026-12-01-internal-baseline.md),
a supported Linux build host, QEMU/OVMF and the [native source lock](../../system/native/sources.lock).\
**Deliverables** · Build manifest and logs, clean and cached build procedure,
boot evidence, toolchain/libc/init ADR decisions, and an offline serial test.

## Milestone P01-M01 · Trace and reproduce the preview

**Status** · VERIFIED

- **P01-T01 — VERIFIED.** Two clean builds of the frozen baseline used the
  same host tools. The comparison traced work-path differences to CPython
  inside the initramfs and isolated clock and UID/GID differences in ISO
  metadata. See the [build comparison checkpoint](../checkpoints/2026-12-01-native-reproducibility.md).
- **P01-T02 — VERIFIED.** The builder normalizes outer ISO timestamps and Rock
  Ridge ownership, and the static CPython executable no longer contains its
  work path. Clean builds on one Ubuntu 24.04 WSL host matched at all four
  stages and booted through UEFI and Field Notes. CI produced the same ISO.
  A variation build found a
  time zone dependency, [BSH-024](../KNOWN_ISSUES.md#bsh-024), which was also
  fixed and retested.
  See the [normalization checkpoint](../checkpoints/2026-12-01-native-normalization.md).
  Integrated through [PR #5](https://github.com/opbsd/RootWeave/pull/5).
- **P01-T03 — VERIFIED.** Cold and warm builds matched on Arch. A changed
  patch, configure input and tracked host tool each invalidated the tree.
  The retry after a killed warm build rebuilt from the checksum-verified
  download cache and matched the completed changed-input build.
  See the [build tree checkpoint](../checkpoints/2026-12-01-native-build-tree.md).
  Integrated through [PR #6](https://github.com/opbsd/RootWeave/pull/6).
- **P01-T04 — VERIFIED.** The artifact identifies the project and source
  inputs, tracked host tools and image-stage hashes. CI records runner
  packages and pins the workflow Actions. The builder rejected invalid
  source locks and bad downloads, then repaired an isolated corrupt cache
  and reproduced the Arch ISO. The
  [provenance checkpoint](../checkpoints/2026-12-02-native-provenance.md)
  records the upstream signatures and published-byte checks.

## Milestone P01-M02 · Core decisions and console

- The [RootWeave rename](../checkpoints/2026-12-02-rootweave-rename.md)
  covers the console preview and its build outputs.
- **P01-T05 — VERIFIED.** Two clean builds in the pinned Bookworm environment
  reproduced the static musl sysroot, a C probe and BusyBox using the
  Bootlin x86-64 musl seed. The isolated linkage checks and the offline
  UEFI guest check passed. [ADR-003](../decisions/0003-toolchain.md)
  records the toolchain contract and self-hosting milestones. See the
  [bootstrap checkpoint](../checkpoints/2026-12-02-bootstrap-toolchain.md).
- **P01-T06 — IN_PROGRESS.** The dynamic C and C++ gate is verified on
  the isolated x86-64 glibc sysroot and the offline UEFI guest. See the
  [ABI probe checkpoint](../checkpoints/2026-12-03-desktop-abi-probes.md).
  The [headless Qt and Wayland trial](../checkpoints/2026-12-03-qt-wayland.md)
  mapped a dynamic Qt raster surface with Weston and Pixman. The
  [PySide6 trial](../checkpoints/2026-12-03-pyside6.md) passed the same
  guest check using source-built dynamic CPython and a private Qt wheel
  runtime. The [upstream Firefox trial](../checkpoints/2026-12-04-firefox.md)
  reproduced the glibc and GTK overlay and rendered a local page as UID 1000
  in the offline UEFI guest. The
  [source build preparation](../checkpoints/2026-12-04-firefox-source.md)
  passed offline configuration against that sysroot. Complete the
  source build and guest comparison, then continue with the
  remaining application gates in the
  [ADR-002 matrix](../decisions/0002-libc.md#validation).
- **P01-T07 — TODO.** Compare init options in an isolated guest with PID 1
  service and recovery checks. Record [ADR-004](../decisions/0004-init.md).
- **P01-T08 — TODO.** Record boot diagnostics and failure handling. Exercise
  UEFI, regular user, serial logging, no-network boot, and Field Notes across
  the supported firmware paths. Investigate the intermittent KVM startup
  timeouts recorded in P01-T01. Depends on P01-T02 and P01-T04.
- **P01-T09 — TODO.** Re-run and publish traceable build and boot evidence on
  the declared host matrix. Record what the selected libc and init decisions
  change for subsequent phases. Depends on P01-T05 through P01-T08.

## Scope boundary

The [profile direction](../PROFILES.md) and [idea catalog](../IDEAS.md)
record later work. Use the existing Independent Core gates and task
dependencies to resume Phase 01.

## Risks and exit gate

Host GCC and tool versions, embedded paths and timestamps can influence the
output. Test a pinned procedure and record any residual differences before
claiming reproducibility. Exit with a documented independent build, justified
core decisions, and successful automated UEFI and UID 1000 console checks.
