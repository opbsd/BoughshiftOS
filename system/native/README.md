# Boughshift OS native preview

The native x86-64 image is assembled from upstream Linux, musl, BusyBox, and
CPython sources. Boughshift supplies the kernel configuration, initramfs,
initial system configuration, and workspace demo. The Linux EFI stub starts
the kernel directly from the UEFI optical boot image.

The preview opens a serial shell as `boughshift` (UID 1000). Run
`boughshift-demo` to prepare, apply, and undo the Field Notes changes with the
same workspace engine used by the desktop app. The shell's home directory
and trial files live in RAM. See the [master roadmap](../../ROADMAP.md) for
the independent core and desktop milestones.

## Build

Use an x86-64 Linux build host with GCC, binutils, GNU Make, bc, Bison, Flex,
rsync, curl, patch, tar, xz, bzip2, gzip, util-linux, dosfstools, mtools,
xorriso, and the libelf development headers. Kernel builds also use the
host's compiler headers and basic shell utilities. The build downloads and
checks the exact sources listed in [`sources.lock`](sources.lock).

```sh
./tools/build_native.sh
```

Artifacts appear in `dist/native/` with the ISO checksum, resolved kernel and
BusyBox configurations, source lock, build information, and UEFI boot
report. `build-info.txt` records the checkout revision when available,
the exact project inputs, build settings, host tool versions and executable
digests, verified source lock, and hashes of the kernel, both initramfs
representations, EFI image, ISO and auxiliary build files. CI also uploads the
runner image and package versions, build log and QEMU serial log. This
evidence describes the build that ran. Host packages and headers still depend
on the build host.

Set `JOBS` to control compilation parallelism. Downloaded sources are
cached under `${XDG_CACHE_HOME:-$HOME/.cache}/boughshift/native-sources`, and the
default build directory is `build/native/`. Every build verifies all seven
source files in private staging before using them. A cache entry with a bad
digest is replaced only after a fresh HTTPS download passes the lock.
See the [source verification procedure](../../docs/TESTING.md#native-source-verification)
for upstream signatures and checksum evidence.

The builder manages `build-tree/` inside the build directory. It reuses that
tree after a successful build when the source lock, builder, native
configuration, build environment and tracked host tools match. Otherwise, or
if a previous build stopped after starting to modify the tree, it rebuilds
from the checksum-verified download cache. Older layouts next to
`build-tree/` remain available for inspection.

Set `BOUGHSHIFT_NATIVE_REBUILD=1` to rebuild from scratch after changing
host headers, libraries or other inputs outside the fingerprint. This keeps
verified downloads. Keep project files, downloads and outputs outside the
managed tree. Use separate output directories for builds that run in parallel.

The host provides the compiler and build tools. Both guest executables are
linked statically against musl built from the locked source. The build checks
that neither executable has an ELF interpreter or dynamic library
dependencies. The guest includes project files and upstream components.

The [isolated musl bootstrap check](../../docs/TESTING.md#isolated-musl-bootstrap)
provides a separate GCC/binutils and sysroot recipe for ABI experiments.
See the [toolchain decision](../../docs/decisions/0003-toolchain.md) for the
build, host and target contracts.

## Boot and check

Run the serial preview in QEMU using x86-64 OVMF firmware. The runner finds the
4 MiB images from Arch (`/usr/share/edk2/x64`) or Debian and Ubuntu
(`/usr/share/OVMF`). Override the directory with `--ovmf-directory` if
needed. Use Ctrl+A, then X, to exit the interactive QEMU console.

```sh
python tools/run_native_vm.py dist/native/boughshift-native-0.1.0-x86_64.iso
python tools/run_native_vm.py --check --log dist/native/qemu-serial.log \
    dist/native/boughshift-native-0.1.0-x86_64.iso
```

Both modes boot the ISO using UEFI with Secure Boot disabled, and run without
a guest disk or network adapter. The automated check verifies UEFI boot, the
regular user, and the Field Notes trial in the guest.

[Linux EFI stub documentation](https://docs.kernel.org/admin-guide/efi-stub.html) · [Linux initramfs documentation](https://docs.kernel.org/filesystems/ramfs-rootfs-initramfs.html)
