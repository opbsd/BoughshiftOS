# Verification procedures

Run from the repository root and record the source commit, host/tool versions,
inputs, outputs and failures. Keep test state and target disks disposable.
[Current evidence](../STATUS.md) distinguishes local results from CI and
historical releases.

## Workspace engine and desktop

```sh
python -m rootweave --version
python -m unittest discover -s tests -v
QT_QPA_PLATFORM=offscreen python -m tools.check_desktop
QT_QPA_PLATFORM=wayland python -m tools.check_desktop
```

Run the Wayland command from a live compositor session. It sends Qt keyboard
and mouse events, exercises narrow and long paths, stale plans and recovery,
and verifies the requested folder path with a mocked external opener.

For human verification, launch `python -m rootweave --state-dir "$(mktemp -d)"`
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
ROOTWEAVE_NATIVE_BUILD_DIR="$scratch/work" JOBS=4 ./tools/build_native.sh "$scratch/out"
(cd "$scratch/out" && sha256sum -c SHA256SUMS)
python tools/run_native_vm.py --check --log "$scratch/out/qemu-serial.log" \
    "$scratch/out/rootweave-native-0.1.0-x86_64.iso"
```

Preserve `build-info.txt`, the source lock, resolved configurations,
boot layout and serial log. Require UEFI, UID 1000 and the `ROOTWEAVE_NATIVE_CHECK_OK`
marker after Field Notes. The QEMU runner uses an isolated variables file
and 512 MiB RAM. It chooses KVM when usable by its file access test and
otherwise TCG. The check uses no disk, no NIC and Secure Boot disabled.
Confirm the actual firmware and accelerator from the environment or logs.

### Isolated musl bootstrap

On x86-64 Linux, use Docker and curl. Allow about 2 GiB of temporary
container space per run, plus the image and download cache. The acquisition
step requires HTTPS access. The build rechecks private copies of the inputs
inside a network-disabled, digest-pinned container.

```sh
scratch=$(mktemp -d)
./tools/check_bootstrap_toolchain.sh fetch "$scratch/inputs"
for run in a b; do
    ./tools/check_bootstrap_toolchain.sh check "$scratch/inputs" "$scratch/$run"
    (cd "$scratch/$run" && sha256sum -c SHA256SUMS)
done
cmp "$scratch/a/SHA256SUMS" "$scratch/b/SHA256SUMS"
```

Compare the static sysroot tar, the C probe and BusyBox. Inspect
`bootstrap-info.txt` for the expected container, input checksums,
compiler target and sysroot, package inventory and seed host dependencies.
`probe-headers.txt` records the Linux and musl headers. Both linker traces
must use the rebuilt libc and its startup files and resolve absolute link
inputs only within the new sysroot or the seed target GCC runtime directory.
The ELF reports and runtime logs verify static x86-64 executables.

For a negative test, alter the SDK archive in a disposable copy of the
input directory. With a fresh output directory, require checksum rejection
before any source extraction and an empty output. Confirm the original
inputs remain valid with the fetch command.

For a native runtime check, extract and verify `BOOTX64.EFI` from the
baseline ISO as in [Reproducibility](#reproducibility). Prepare a separate
`newc` initramfs containing the rebuilt `bin/busybox` and the probe at
`usr/bin/bootstrap-probe`, with root ownership. Use that kernel and overlay
with QEMU's `-kernel` and `-initrd` options alongside the offline OVMF
settings from [the VM runner](../tools/run_native_vm.py). Check EFI and
UID 1000, run the probe, compare both guest files against `SHA256SUMS`
using Python's `hashlib`, and run `rootweave-demo`. The external
initramfs replaces BusyBox in that guest while the regular ISO test checks
the packaged artifact. See the [toolchain checkpoint](checkpoints/2026-12-02-bootstrap-toolchain.md).

### Dynamic desktop ABI probes

On x86-64 Linux, use Docker and curl for the isolated build. The guest check
also uses QEMU, OVMF, xorriso, mtools and GNU cpio. Build the preview or fetch
the native CI artifact for the intended revision, then verify its checksum.

```sh
scratch=$(mktemp -d)
./tools/check_desktop_abi.sh fetch "$scratch/inputs"
for run in a b; do
    ./tools/check_desktop_abi.sh check "$scratch/inputs" "$scratch/$run"
    (cd "$scratch/$run" && sha256sum -c SHA256SUMS)
done
cmp "$scratch/a/SHA256SUMS" "$scratch/b/SHA256SUMS"
(cd dist/native && sha256sum -c SHA256SUMS)
python3 tools/run_native_vm.py --tcg --check --desktop-abi "$scratch/a" \
    --log "$scratch/desktop-abi-serial.log" dist/native/rootweave-native-0.1.0-x86_64.iso
```

In the offline build, the recipe verifies and stages the locked glibc SDK
sysroot, records target header and link inputs, and inspects the ELF
interpreter, needed libraries and symbol versions of both probes. Compare
the runtime tar hashes across clean builds. The evidence includes the
loader's actual resolutions and the glibc runtime version. The C probe
creates and joins a POSIX thread. The C++ probe catches an exception from
the standard library.

The VM runner reads the preview's EFI kernel from the ISO and adds the
trial files through a disposable initramfs. Inspect the serial transcript
for UID 1000, the staged file hashes, the library paths, both probe outputs
and Field Notes. Use the separate normal ISO check to verify optical boot.
For a negative build test, change the SDK archive in a disposable copy of
the inputs and require checksum rejection with an empty output. For a
negative guest test, stage a disposable overlay without a needed library
and confirm the guest checks fail.

### Headless Qt and Wayland trial

Use the [dynamic ABI build and VM tools](#dynamic-desktop-abi-probes)
with Python 3.11 or later. Fetch the locked Debian binary fixtures into
the same input directory as the Bootlin SDK. The offline build stages
their shared libraries alongside the Bootlin glibc and compiles the probe
against the staged Qt headers.

```sh
scratch=$(mktemp -d)
./tools/check_desktop_abi.sh fetch "$scratch/inputs"
python3 tools/prepare_qt_wayland.py fetch "$scratch/inputs"
for run in a b; do
    ./tools/check_desktop_abi.sh check "$scratch/inputs" "$scratch/$run" --qt-wayland
    (cd "$scratch/$run" && sha256sum -c SHA256SUMS)
done
cmp "$scratch/a/SHA256SUMS" "$scratch/b/SHA256SUMS"
(cd dist/native && sha256sum -c SHA256SUMS)
python3 tools/run_native_vm.py --tcg --check --desktop-abi "$scratch/a" --qt-wayland \
    --log "$scratch/qt-wayland-serial.log" dist/native/rootweave-native-0.1.0-x86_64.iso
```

Inspect `wayland-inputs.sha256`, `wayland-link.txt`, `wayland-elf.txt`
and `wayland-loader.txt` for the package inputs and the client and module
dependencies. The guest runs Weston headless with Pixman and loads Qt's
Wayland platform plugin as UID 1000. Require a shared-memory buffer on an
XDG-configured surface, a commit, and the compositor's output-enter event
for that surface. The log also records the original ABI probes and Field
Notes. For a negative test, remove the XDG shell integration from a
disposable copy of the overlay. Update that copy's tar checksum and
require the guest check to fail.

### Dynamic CPython and PySide6 trial

Use the [headless Wayland procedure](#headless-qt-and-wayland-trial)
with the `--pyside6` option for fixture acquisition, build and guest
verification. This option also runs the C++ Qt probe. Allow 1 GiB for
the guest and space for the host and target CPython builds.

```sh
scratch=$(mktemp -d)
./tools/check_desktop_abi.sh fetch "$scratch/inputs"
python3 tools/prepare_qt_wayland.py fetch "$scratch/inputs" --pyside6
for run in a b; do
    ./tools/check_desktop_abi.sh check "$scratch/inputs" "$scratch/$run" --pyside6
    (cd "$scratch/$run" && sha256sum -c SHA256SUMS)
done
cmp "$scratch/a/SHA256SUMS" "$scratch/b/SHA256SUMS"
(cd dist/native && sha256sum -c SHA256SUMS)
python3 tools/run_native_vm.py --tcg --check --desktop-abi "$scratch/a" --pyside6 \
    --log "$scratch/pyside6-serial.log" dist/native/rootweave-native-0.1.0-x86_64.iso
```

Inspect `pyside6-inputs.sha256`, `pyside6-cpython-build.log`,
`pyside6-loader.txt` and `pyside6-elf.txt`. The interpreter must request
the Bootlin glibc loader and resolve its shared `libpython`. The guest
must import `PySide6.QtGui`, resolve its Qt libraries and Wayland plugin
within the wheel's private prefix, and map the raster surface through
Weston as UID 1000. The regular preview continues to use its static
interpreter.

For a negative test, remove the private `libqwayland.so` from a
disposable copy of the overlay and update that copy's tar checksum.
Require the C++ Qt check and PySide6 import to pass and the PySide6
guest check to fail.

### Upstream Firefox headless trial

Use the [desktop ABI build tools](#dynamic-desktop-abi-probes) and an
x86-64 native preview ISO with its checksum. Fetch Firefox ESR and the
locked Debian library fixtures before starting the offline builds.

```sh
scratch=$(mktemp -d)
./tools/check_desktop_abi.sh fetch "$scratch/inputs"
python3 tools/prepare_firefox.py fetch "$scratch/inputs"
for run in a b; do
    ./tools/check_desktop_abi.sh check "$scratch/inputs" "$scratch/$run" --firefox
    (cd "$scratch/$run" && sha256sum -c SHA256SUMS)
done
cmp "$scratch/a/SHA256SUMS" "$scratch/b/SHA256SUMS"
(cd dist/native && sha256sum -c SHA256SUMS)
python3 tools/run_native_vm.py --tcg --check --desktop-abi "$scratch/a" --firefox \
    --log "$scratch/firefox-serial.log" dist/native/rootweave-native-0.1.0-x86_64.iso
```

Look in `firefox-elf.txt` for the upstream ELF interpreter, needed
libraries and symbol versions. The staged loader report shows the
resolved dependencies after the overlay assembly. The guest uses a
fresh profile and renders a local HTML file to an expected-size PNG
as UID 1000. The boot uses 2 GiB with no disk or network adapter.
The [Firefox checkpoint](checkpoints/2026-12-04-firefox.md) records
the upstream signature, runtime inputs and scope of the result.

### Source-built Firefox ABI trial

The local trial uses an Arch x86-64 build host with Clang and LLD 23,
Rust, Cargo, Python, Node.js, GNU make, pkgconf, Bubblewrap, curl, GNU
tar, zstd and dpkg-deb. The [checkpoint](checkpoints/2026-12-04-firefox-source.md)
records the tested host versions. The [source build lock](../system/native/firefox/source-build.lock)
supplies Mozilla's source archive, additional Arch host tools and Debian
target development files. The Bootlin SDK supplies the target glibc and
C++ runtime. Preparation converts absolute development library symlinks
into relative links within the staged sysroot. The build namespace mounts
the host tools, source and sysroot read-only and has no network access.

```sh
mkdir -p build
scratch=$(mktemp -d "$PWD/build/firefox-source.XXXXXXXX")
python3 tools/prepare_firefox_source.py fetch "$scratch/inputs"
python3 tools/prepare_firefox_source.py prepare "$scratch/inputs" "$scratch/work"
tools/run_firefox_source.sh "$scratch/work" configure
tools/run_firefox_source.sh "$scratch/work" build -j 7
tools/run_firefox_source.sh "$scratch/work" package
./tools/check_desktop_abi.sh check "$scratch/inputs" "$scratch/core"
browser=$(find "$scratch/work/obj/dist" -maxdepth 1 -name 'firefox-*.tar.xz' -print -quit)
python3 tools/prepare_firefox_source.py overlay "$scratch/work" "$browser" "$scratch/core" "$scratch/guest"
(cd dist/native && sha256sum -c SHA256SUMS)
python3 tools/run_native_vm.py --tcg --check --desktop-abi "$scratch/guest" --firefox \
    --log "$scratch/firefox-source-serial.log" dist/native/rootweave-native-0.1.0-x86_64.iso
```

The source build uses the experimental [mozconfig](../system/native/firefox/source-build.mozconfig).
The guest overlay records the packaged browser checksum, ELF requirements
and resolved libraries. It runs the same local HTML screenshot probe
as the upstream binary. Place the workspace on a Linux filesystem with
room for the extracted source tree, build objects and guest overlay.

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

Archive the intended Git revision and build from that archive with two new
work and output directories. Use the same host tool versions, verified source
inputs, `SOURCE_DATE_EPOCH`, UID/GID, locale, time zone and job count in each
build. Record the paths and build times. Verify each ISO against its own
`SHA256SUMS`, then compare the four stages independently.

```sh
revision=$(git rev-parse HEAD)
scratch=$(mktemp -d)
mkdir "$scratch/source"
git archive "$revision" | tar -xf - -C "$scratch/source"
for run in a b; do
    LC_ALL=C TZ=UTC JOBS=8 SOURCE_DATE_EPOCH=1795996800 \
        ROOTWEAVE_NATIVE_BUILD_DIR="$scratch/$run/work" \
        "$scratch/source/tools/build_native.sh" "$scratch/$run/out"
    (cd "$scratch/$run/out" && sha256sum -c SHA256SUMS)
done
```

- Current builders keep kernel artifacts under
  `work/build-tree/kernel/arch/x86/boot/bzImage`. When reproducing an older
  revision, follow the verification instructions in that revision.
- The kernel's `usr/initramfs_inc_data` is the gzip payload linked into the
  kernel. Check that it decompresses to `usr/initramfs_data.cpio`.
  Compare both hashes and use `cpio -itv --numeric-uid-gid` to inspect entry
  order, owners, modes and times if either differs. Compare the contents of
  changed entries.
- Extract the EFI boot image from each ISO with
  `xorriso -osirrox on -indev IMAGE -extract /efi.img OUTPUT`.
  Extract the EFI executable with
  `mcopy -i OUTPUT ::/EFI/BOOT/BOOTX64.EFI BOOTX64.EFI` and compare it with
  the corresponding kernel. Inspect FAT metadata separately if needed.
- For the outer ISO, use `cmp -l` for byte offsets and
  `xorriso -indev IMAGE -pvd_info -lsdl / /efi.img --` for volume and file
  timestamps and Rock Ridge ownership. Use
  `xorriso -indev IMAGE -find / -exec report_lba --` to identify payload
  extents.

Use work paths of different lengths and different caller time zones when
checking independence from the environment. `out/kernel.config` records the
work path and is outside the image.

Record path, clock and UID/GID variations separately. To examine UID/GID at
one absolute work path, preserve the first run's artifacts and move its work
and output directories away before repeating the build there under the
alternate identity. Record whether the alternate identity used a user
namespace. A fixed-input repack of the EFI image can isolate outer ISO
metadata from changes in the embedded payload.

Download a current native CI artifact with
`gh run download RUN_ID -R opbsd/RootWeave -n rootweave-native -D DIRECTORY`.
For archived runs, use the artifact listed on the run page. Verify each
download against its own `SHA256SUMS` and repeat the ISO and EFI checks.

### Build tree reuse and recovery

Use the same disposable build directory for the following runs and preserve
the four stage digests and ISO from each completed build before the next
run changes the tree. Copy the seven verified files into a separate
`XDG_CACHE_HOME` to exercise changes to locked inputs.

1. Build cold, then repeat with the same inputs and a separate output
   directory. Require the reuse message and matching stage digests.
2. Change a locked source or patch with its corresponding digest in a
   disposable checkout. Build using the same build directory. Require the
   clean message and inspect the extracted source for the change. A change
   to an effective configure input or tracked tool must also select a
   clean tree.
3. Interrupt a build after it starts modifying a previously successful
   tree. Re-run the same inputs and require a clean build. Compare the
   recovered artifacts with a completed build using those inputs.
4. Verify the ISO checksums and boot a representative image for each
   input set. Confirm that invalidation leaves the download cache and
   unrelated files next to `build-tree/` intact.

## Security and integrity

Verify negative cases in disposable caches or VM images. Review changes to CI
permissions and dependencies. Keep fixture packages and keys separate from
production trust.

Check non-root operation, rejected symlinks, exact selected paths, stale
plans and recovery that preserves later edits. Validate the applicable
privilege and threat model before enabling new host-facing behavior.

### Native source verification

The builder checks the seven source files against SHA-256 digests in
[`sources.lock`](../system/native/sources.lock), before it can modify the
managed tree. CI restores only archive and patch files. The cache key is the
lock digest, and restores still pass through the same checks as downloads.

Copy the verified downloads to a private `XDG_CACHE_HOME`. Corrupt a cache
entry and run with the same build directory and separate output. Verify the
refetched file against the lock and compare the completed image and its
stage hashes. Repeat with a failing download or a disposable `curl` fixture
that returns the wrong bytes. Require failure before extraction, an
unchanged build-tree state, and preserved last successful output. Repeat
with missing, duplicate or malformed lock rows in a disposable checkout.

When reviewing changes to the lock, use a separate keyring and verify the
downloaded bytes against upstream evidence before accepting the new digests.
Use Linux's detached OpenPGP signature on the decompressed tar stream,
musl's detached OpenPGP signature on the compressed archive, and CPython's
Sigstore bundle with the release manager identity and issuer published for
the release series. Compare BusyBox to its published SHA-256 sidecar and
match each musl patch to the cited upstream mailing-list attachment.
Record the exact artifacts, signer fingerprints or identity, and results.
The [P01-T04 checkpoint](checkpoints/2026-12-02-native-provenance.md#upstream-checks)
records the checks for the current lock. Build-time digest checks and the
source audit cover separate steps. Release signing is tracked in Phase 12.
