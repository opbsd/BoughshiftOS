# Verification procedures

Run from the repository root and record the source commit, host/tool versions,
inputs, outputs and failures. Keep test state and target disks disposable.
[Current evidence](../STATUS.md) distinguishes local results from CI and
historical releases.

## Workspace engine and desktop

```sh
python -m boughshift --version
python -m unittest discover -s tests -v
QT_QPA_PLATFORM=offscreen python -m tools.check_desktop
QT_QPA_PLATFORM=wayland python -m tools.check_desktop
```

Run the Wayland command from a live compositor session. It sends Qt keyboard
and mouse events, exercises narrow and long paths, stale plans and recovery,
and verifies the requested folder path with a mocked external opener.

For human verification, launch `python -m boughshift --state-dir "$(mktemp -d)"`
and follow the [Field Notes workflow](../README.md#try-the-workflow). Select
only `style.css`, keep the conflict in `route.txt` and the unselected
`palette.txt` out of Main, and open the preview in the actual file manager and
browser. In the preview the dark style and newer Main headline appear together.
Generate a disposable file in Trial and check that Apply leaves it there.
Confirm exactly one file changed in Main, then Undo and verify it restores the
CSS. Check keyboard navigation, mouse actions, visible focus, light and dark
palettes, long paths and supported scaling for GUI changes.

## Native build and UEFI

Install the tools in the [native guide](../system/native/README.md). For an
independent work tree and artifacts on a Linux filesystem:

```sh
scratch=$(mktemp -d)
BOUGHSHIFT_NATIVE_BUILD_DIR="$scratch/work" JOBS=4 ./tools/build_native.sh "$scratch/out"
(cd "$scratch/out" && sha256sum -c SHA256SUMS)
python tools/run_native_vm.py --check --log "$scratch/out/qemu-serial.log" \
    "$scratch/out/boughshift-native-0.1.0-x86_64.iso"
```

Record compiler and build tools, seven verified source inputs, boot layout
and serial log. Require UEFI, UID 1000 and the `BOUGHSHIFT_NATIVE_CHECK_OK`
marker after Field Notes. The QEMU runner uses an isolated variables file
and 512 MiB RAM. It chooses KVM when usable by its file access test and
otherwise TCG. The check uses no disk, no NIC and Secure Boot disabled.
Confirm the actual firmware and accelerator from the environment or logs.

## Recovery

```sh
python -m unittest discover -s tests -v \
    -k recover
```

The normal suite exercises process exit around the pending record and final
commit, concurrent Apply, catalog write errors and external edits. Check the
baseline and trial state after restart, staging cleanup, and refusal to
overwrite later edits. After changes to the transaction format, retain exact
previous-format fixtures and rerun at each write boundary.

For real ENOSPC, use a bounded, disposable VM disk. Place the store on that
disk with Main on a separate filesystem, then fill the disk before catalog
publication. Repeat with Main on the disk and the store on a separate
filesystem, filling the disk between two Main writes. Verify pending state,
free space, recover through a fresh store instance and retry Apply. The
[transaction checkpoint](checkpoints/2026-12-01-transaction-recovery.md)
records both setups and the observed results.

## Packaging and installer

The [historical Arch recipe](../packaging/arch/README.md) can build the app
into a temporary output directory as a regular user. Start with a known commit:
`./packaging/arch/build.sh HEAD "$(mktemp -d)"`. Verify its internal test
suite, package contents and desktop launcher. Use a disposable Arch VM for
installation instead of the host.

Native packaging and the installer are planned. When available, test signed
install, update, removal, rejection of invalid metadata and recovery. Install
to a new empty virtual disk, disconnect the ISO and restart. Check the normal
user, seeded files, written boot entry and recovery after an interrupted update.

## Hardware

For approved test systems, record GPU, storage, firmware and Secure Boot
mode, driver and software versions, and media hash. Boot the correct
disposable image, then test graphics, input, network, audio, Bluetooth,
suspend, power, updates and compatibility as specified in
[Phase 11](phases/11-hardware-compatibility.md). Test Btrfs and ext4 only
when each layout is supported. Preserve user disks during firmware and
installer experiments.

## Reproducibility

Use two new work and output directories with identical source tree, fixed
host tools, `SOURCE_DATE_EPOCH`, UID policy and build parameters. Save both
checksums and compare artifacts. Repeat with deliberate variations in work
path, time and host separately.

For the known CI case, download both
[built artifacts](checkpoints/2026-12-01-baseline-reconciliation.md#ci-artifacts-and-reproducibility)
with `gh run download RUN_ID -R opbsd/BoughshiftOS -n boughshift-native -D DIRECTORY`.
Use each artifact's `SHA256SUMS`, then compare the ISOs with `cmp -l`.
Use `xorriso -indev IMAGE -pvd_info` and `-lsdl / /efi.img` to inspect ISO
metadata. To compare the embedded EFI image, extract it with
`xorriso -osirrox on -indev IMAGE -extract /efi.img OUTPUT` and compare
its hash across runs. If EFI differs, compare its kernel file and then the
embedded initramfs contents, order, modes, owners and timestamps separately.

## Security and integrity

Treat locked checksums, upstream signatures and release signatures as
separate assertions. Verify negative cases in disposable caches or VM images.
For a source-lock check, use a temporary cache derived from the verified
inputs, alter a test copy and confirm the build replaces it only with an input
matching the lock or fails clearly. Review changes to CI permissions and
dependencies. Keep fixture packages and keys separate from production trust.

Check non-root operation, rejected symlinks, exact selected paths, stale
plans and recovery that preserves later edits. Validate the applicable
privilege and threat model before enabling new host-facing behavior.
