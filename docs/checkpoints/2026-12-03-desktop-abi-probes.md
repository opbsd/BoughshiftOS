# 2026-12-03 · Dynamic desktop ABI probes

[Previous engineering checkpoint](2026-12-02-bootstrap-toolchain.md) ·
[Phase 01](../phases/01-independent-core.md) · [ADR-002](../decisions/0002-libc.md) ·
[Verification procedure](../TESTING.md#dynamic-desktop-abi-probes)

## Revision and inputs

The trial started at `main` revision
`299d2478968b7bbf66ab713c5537be5065843fe9` (tree
`2bba3d41ad9f35fa8fe66c83afe3646e49964522`). The tested Git blobs are
`cf8653861e362e453c8ee40d59b7191a0d38b96a` for
`tools/check_desktop_abi.sh`, `68cd0dc7a69fcb5770b4e7e48b929c7ff3d1a030`
for `system/native/desktop-abi.lock` and
`71d81840d91073d9069a5963ceb33eb068ff0555` for the native VM runner.
The workflow builds twice and downloads the same run's native image for
the guest check.

The Bootlin x86-64 glibc SDK matches the
[publisher checksum](https://toolchains.bootlin.com/downloads/releases/toolchains/x86-64/tarballs/x86-64--glibc--stable-2026.08-1.sha256).
The [release inventory](https://toolchains.bootlin.com/releases_x86-64.html)
identifies GCC 15.3.0, GNU binutils 2.45.1, Linux UAPI 5.10.269 and
glibc `2.44-36-g2d5421ffca8893534d5e02ad38c28acd8e778fa3`. The loader
reports glibc 2.44 at runtime. The compiler identifies as
`x86_64-buildroot-linux-gnu`. The trial stages the headers, startup objects
and libraries from the locked SDK in a fresh sysroot and passes it explicitly.
A source rebuild and independent publisher signature check remain open.

The local builds used a network-disabled Bubblewrap namespace and the same
official Bookworm amd64 image as the musl bootstrap, manifest digest
`sha256:b765161432055d7be460cd148fd0b04e2ccafde49235e0e81bf95abc08295f1b`.
The manifest and all four layers matched their registry digests.
Local Docker socket access was unavailable. The GitHub workflow exercises
the Docker entry point.

## Build and ELF evidence

The static reference reproduced the previous musl sysroot tar, C probe and
BusyBox hashes. The glibc link traces resolved the target startup objects
and libc within the staged sysroot. The SDK's compiler runtime search copy
of `libgcc_s.so.1` and `libstdc++.so.6` matched the copies in the sysroot
and overlay. The C and C++ ELF interpreter is
`/lib64/ld-linux-x86-64.so.2`, with default library directories
`/lib64` and `/usr/lib64`. Both probes use x86-64 ELF without an embedded
library search override.

- The C probe needs `libc.so.6` and symbols versioned `GLIBC_2.2.5`,
  `GLIBC_2.4` and `GLIBC_2.34`. It creates and joins a POSIX thread.
- The C++ probe needs `libstdc++.so.6`, `libm.so.6`, `libgcc_s.so.1`
  and `libc.so.6`. The highest observed requirements in each version
  family are `GLIBCXX_3.4.32`, `CXXABI_1.3.9`, `GCC_3.0` and
  `GLIBC_2.34`. It catches a standard-library exception and prints 42.

The first complete pair of builds differed in the C++ executable. A
libstdc++ assertion embedded the absolute path to `bits/stl_vector.h`.
The compiler now maps the disposable build prefix. Two final builds with
different-length work paths produced identical probe and runtime tar
bytes. Modifying the SDK archive in a disposable copy triggered checksum
rejection before extraction and left the output directory empty.

```text
30debf8efcc1b20a03fec8fe4f7908918230d6c18d84a2d0a7d5c085e90b8cbe  desktop-abi-c
91b4d5b29e83b37513275efbd6d6492422d1e80461dcfa03db9839e279694c3b  desktop-abi-cxx
f291d39e9b72fa7231b1e95293657b2f7473d78c059b3970212e5785b9099d38  runtime.tar
```

## Offline guest evidence

The Arch-built preview came from `931aebd7776fc7a8eca3afd40ec18ddb0151cbfd`,
the same tree as the starting revision. Its ISO passed SHA-256 verification
(`faf1f6a2a0470e55c313762528c654a528a58342fe69d543678e711f006cbcd5`).
The extracted EFI kernel matched its build manifest
(`95158775f5fa21ef044d6fe1765374be732602550cbc39ce666a4ce8da61a61a`).
The VM used QEMU 11.1.3, OVMF, TCG, no network adapter and no disk. The
first regular KVM boot timed out before the serial prompt. The regular
optical boot passed under TCG. P01-T08 tracks KVM startup investigation.

The first overlay placed libraries under `/lib` and `/usr/lib` and failed
with an unresolved libc. The loader diagnostics identified the SDK's
`lib64` directories. With those directories, the guest verified all seven
file hashes, ran both probes as UID 1000 and passed Field Notes Prepare,
Apply and Undo. Moving `libstdc++.so.6` into `/usr/lib` in a disposable
overlay passed the hash check with its revised manifest and then failed
at C++ library resolution as expected. The 27 engine tests and four
offscreen desktop tests also passed.

## Next step

P01-T06 remains **IN_PROGRESS**. Start from the isolated glibc trial and
lock the Qt and Wayland dependency inputs for a headless compositor and
Qt client. Boot a disposable guest, start the compositor as UID 1000 and
require a Qt Wayland client to connect and exit successfully. Record its
plugin and loader resolutions. PySide6, browsers, Steam and Proton,
NVIDIA, 32-bit libraries, ABI package rejection and a desktop ABI decision
remain open in the [validation matrix](../decisions/0002-libc.md#validation).
