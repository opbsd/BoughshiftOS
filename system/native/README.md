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
report. Set `JOBS` to control compilation parallelism. Downloaded sources are
cached under `${XDG_CACHE_HOME:-$HOME/.cache}/boughshift/native-sources`, and the
default build directory is `build/native/`.

The build stops if a guest executable contains its work path. A build directory
made by an older builder can trigger this. Choose a new one with
`BOUGHSHIFT_NATIVE_BUILD_DIR`, or remove the old directory, and build again.

The host provides the compiler and build tools. Both guest executables are
linked statically against musl built from the locked source. The build checks
that neither executable has an ELF interpreter or dynamic library
dependencies. The guest includes project files and upstream components.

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
