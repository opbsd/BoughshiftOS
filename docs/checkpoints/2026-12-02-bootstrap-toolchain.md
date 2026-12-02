# 2026-12-02 · Isolated musl bootstrap toolchain

[Previous checkpoint](2026-12-02-native-provenance.md) ·
[Phase 01](../phases/01-independent-core.md) ·
[ADR-003](../decisions/0003-toolchain.md) · [Current status](../../STATUS.md)

## Revision and inputs

P01-T05 started from `main` at
`2553a1139d6e169d118d1ea0fbd3098e7ae9139d` (tree
`1a10ef40abba8c609d18fe481bf0fe7878793249`).
The tested recipe `tools/check_bootstrap_toolchain.sh` has Git blob
`4bad7b39fce41afb318aef97fda74538e9e2375f`.
The new `system/native/bootstrap.lock` has blob
`baf3734ece17b90897abf43aa1dc1ff5fb5a152a`. The CI job runs the separate
bootstrap check. The normal image builder, source lock and image
configurations retain their baseline blobs.

The Bootlin `x86-64--musl--stable-2026.08-1` archive matches the
[publisher SHA-256 sidecar](https://toolchains.bootlin.com/downloads/releases/toolchains/x86-64/tarballs/x86-64--musl--stable-2026.08-1.sha256).
Publisher signature verification remains open for the SDK. The Bookworm
build environment is the official linux/amd64 image at manifest digest
`sha256:b765161432055d7be460cd148fd0b04e2ccafde49235e0e81bf95abc08295f1b`.
The project lock supplies Linux 6.18.66, musl 1.2.6, the three musl
patches and BusyBox 1.38.0. See the [earlier upstream audit](2026-12-02-native-provenance.md#upstream-checks).

## Host and target inventory

- The existing Arch build uses `x86_64-pc-linux-gnu`, GCC 16.2.1,
  GNU ld 2.47 and an unset compiler sysroot. Its compiler search begins
  under `/usr/lib/gcc/x86_64-pc-linux-gnu/16` and includes the host
  `/lib` and `/usr/lib`. The host packages include glibc
  `2.44+r78+gfcfb867c58ab-1`, linux-api-headers `7.3-1`, libelf
  `0.197-1` and GNU Make `4.4.1-3`. GNU ld reports `elf_x86_64`,
  `elf_i386`, `elf32_x86_64`, `i386pep` and `elf64bpf`. The native
  builder adds the project Linux UAPI and compiles BusyBox and CPython
  through the musl wrapper.
- The pinned Bookworm host uses native `x86_64-linux-gnu` GCC
  `12.2.0-14+deb12u1`, GNU binutils `2.40-2`, glibc
  `2.36-9+deb12u14` and GNU Make `4.3-4.1`. Its native compiler
  sysroot is unset and its search includes Debian's x86-64 host paths.
  Host GCC builds the Linux header generator and BusyBox Kconfig tools.
- The Bootlin seed identifies as `x86_64-buildroot-linux-musl`, GCC
  15.3.0 and GNU binutils 2.45.1. Its linker supports `elf_x86_64`,
  `elf32_x86_64`, `elf_i386` and `elf_iamcu`. Its host programs use
  Bookworm's glibc loader, libc, libm and libdl. The seed includes the
  GMP, MPFR and MPC libraries used by `cc1`. The compiler's implicit
  sysroot points into the SDK, so the recipe removes that directory and
  checks the explicit empty sysroot before building it. The linker
  reports the rebuilt CRT objects and `libc.a` plus the seed's
  `libgcc.a`, `libgcc_eh.a` and GCC CRT objects.

`bootstrap-info.txt` preserves the full compiler search paths, linker
emulations, host package inventory, host-side dynamic loader results
and recipe hashes. The CLI and validation procedure are in
[Testing](../TESTING.md#isolated-musl-bootstrap).

## Build evidence and corrections

The two final builds used separately created work directories and offline
Bubblewrap namespaces from the same Debian OCI image, with the original
image manifest and layers verified by SHA-256. The parent system was
Arch x86-64 on `7.3.6-arch1-2`. Local Docker socket access was unavailable.
The branch workflow exercises the Docker entry point. The build hashes
below cover comparable payloads. The diagnostic logs also contain
workspace paths and runtime loader addresses.

The first attempt found that the pinned host image lacks rsync, which
Linux uses to copy the sanitized headers in `headers_install`. The trial
uses the `headers` target and copies the exported header files. All
1,028 Linux UAPI headers matched the prior preview's
`headers_install` output. The first complete builds matched at the
executable level but showed a wall-clock timestamp in the `libc.a`
symbol index. The archive members were identical. Explicit deterministic
mode for the seed's ar and ranlib made the complete sysroot repeatable.

```text
cca24e6f629c04db797e0b33a06af7cf2813ac880fc2398429a932cd484636b8  abi-probe
e26297e8f5148b08f8936d1937efbbd3c49bcb7981474439efe293de09820fd4  busybox
e7f4effb063abaaea580681f1e7def603ca4736dbbfb9f61bff29842f3477c46  sysroot.tar
```

Both binaries are static x86-64 ELF and ran in the isolated build
environment. Header and link traces resolved musl, Linux UAPI and startup
files in the rebuilt sysroot. A corrupt SDK archive was rejected before
extraction and produced no artifacts. Fetching into an empty input
directory and rechecking the downloaded files both passed. The 27 engine
tests and four desktop checks each on offscreen Qt and KDE/Wayland passed.

## Native guest

The regular ISO came from the
[base revision CI run](https://github.com/opbsd/BoughshiftOS/actions/runs/46776059415).
Its ISO checksum was `4729cd7729eb70bf6c40f80c372a02f978d074e326c84361e2b90892244d5405`.
The extracted EFI kernel matched the base manifest
(`6ea773ff3b592234817db7e3d03b497c2a0026ceba68d7e45656acf5fda5abb4`).
QEMU 11.1.3 and OVMF 202608-1 booted it through the EFI stub using TCG,
with a supplemental initramfs containing the rebuilt BusyBox and probe.
The guest ran the probe as UID 1000, matched both guest file hashes
against the build, and passed Field Notes Prepare, Apply and Undo. The
test used no guest disk or network adapter. This tests the new binaries
in the existing guest and regular CI tests the packaged preview ISO.

## Handoff

P01-T06 starts with the [desktop ABI test matrix](../decisions/0002-libc.md#validation).
Run the bootstrap check from [Testing](../TESTING.md#isolated-musl-bootstrap)
for a static reference. Lock a separate glibc seed and sysroot, then record
the interpreter, libraries and symbol versions of a dynamically linked C
probe and execute it in the target guest. CPython, dynamic target
libraries, other build architectures and source builds of the compiler
were outside the bootstrap experiment.
