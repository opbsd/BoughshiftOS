# Boughshift OS live image

The x86-64 profile boots with systemd-boot and starts Plasma Wayland as the
regular `boughshift` live user. Boughshift opens on login and is available in the
application menu. Dolphin, Firefox, Konsole, NetworkManager, and PipeWire are
included. The live session uses a temporary overlay for its data.

## Build in an Arch VM

Install Archiso in a disposable Arch build VM and copy in this checkout and a
[built Boughshift package](../../packaging/arch/README.md).

```sh
sudo pacman -Syu --needed archiso
sudo ./tools/build_live.sh dist/arch/boughshift-0.1.0-1-any.pkg.tar.zst dist/live
```

The build script creates a temporary pacman repository for the local package.
It uses signature verification for packages from the Arch mirrors. The output
contains the ISO, its SHA-256, the installed package manifest, the UEFI boot
report, the build command, and an archive of the profile and wrapper used.
The Arch mirrors are rolling repositories. The package manifest records the
versions chosen by the build.

## Boot and try Field Notes

On an Arch host with QEMU, KVM, and EDK II firmware:

```sh
./tools/run_live_vm.sh dist/live/boughshift-YYYY.MM.DD-x86_64.iso
```

The VM uses UEFI firmware and starts without a network adapter or a hard disk.
After Plasma starts, follow the [Field Notes walkthrough](../../README.md#try-the-workflow).
Check only `style.css`, prepare a trial, and open it in Dolphin. Firefox should
show the newer headline from Main with the dark stylesheet from the branch.
Apply the reviewed file, then undo it and check that the original stylesheet
returns.
