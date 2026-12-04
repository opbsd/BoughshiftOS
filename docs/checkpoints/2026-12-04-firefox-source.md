# 2026-12-04 · Source-built Firefox ABI trial

[Previous engineering checkpoint](2026-12-04-firefox.md) ·
[Phase 01](../phases/01-independent-core.md) ·
[ADR-002](../decisions/0002-libc.md) ·
[Verification procedure](../TESTING.md#source-built-firefox-abi-trial)

## Revision and inputs

The trial started at `main` revision
`33890c0e7fd2808fd0a4ffe05a210b09a3caf702` (tree
`9e9ee03a050893fb08164db1760fe25aa791ccc9`). The
[source build lock](../../system/native/firefox/source-build.lock)
records the Firefox 153.8.0 ESR source archive, Debian Bookworm target
development packages, and additional Arch host tools. The source SHA-256
`824d5e0bbcae30825ee4ec3267d21018b01d33ac2fda50065de8c41153d4ec85`
matches the [same signed Mozilla manifest](2026-12-04-firefox.md#revision-and-inputs)
as the upstream binary. Debian payload hashes match the AMD64 indexes
verified against the signed Bookworm and Bookworm Security metadata.
The Arch packages for NASM, cbindgen and WASI passed checksum and detached
signature verification before staging. The target uses the existing
[Bootlin x86-64 glibc SDK](../../system/native/desktop-abi.lock).

The local Arch host used Clang, LLD and LLVM 23.1.5, Rust and Cargo
1.100.1, Python 3.14.10, Node.js 26.13.1, GNU make 4.4.1 and pkgconf
3.0.11. Clang, LLD, Rust and Cargo matched their executables in the
signature-verified cached Arch packages. The package SHA-256 values were

```text
8edbba1b9661bf57e38a8e947c684f4599a7f9e53d6f911d66bd30e2b22a0813  clang-23.1.5-1-x86_64.pkg.tar.zst
5c9613f1d807d4f5b0d9ae9d70163026732ce12934b9d891d28922036ccebdcb  llvm-libs-23.1.5-1-x86_64.pkg.tar.zst
48f8e5b8c14b30bfb8a22a67303b1fa4204535f0793a386432a57227d3d2ecb2  lld-23.1.5-1-x86_64.pkg.tar.zst
0ad611a0d46937ef2e602da5821147b39b2db35047824cf4ddcbf72c75e4156b  rust-1:1.100.1-1-x86_64.pkg.tar.zst
```

The builder mounts the host tools, target sysroot and source
tree read-only in a Bubblewrap namespace with no network. Target ELF
linking uses Bootlin glibc 2.44 and the SDK's GCC 15.3.0 C++ headers
and runtime. The host compiler binaries run against the Arch host
runtime. The [mozconfig](../../system/native/firefox/source-build.mozconfig)
uses `-O1`, the default GTK toolkit and upstream unofficial branding.
It omits tests, debug symbols, the updater and the crash reporter.
The configuration retains the WASI sandboxed libraries. See the
[Mozilla build documentation](https://firefox-source-docs.mozilla.org/setup/linux_build.html).

## Configuration evidence

A Clang C++ probe linked against the staged Bootlin sysroot and ran
with its `/lib64/ld-linux-x86-64.so.2` loader. The first Firefox
configure attempt found the glibc compiler but could not map the
Bootlin vendor triple to Rust. The final target triple
`x86_64-unknown-linux-gnu` maps to the Rust target while retaining
the explicit Bootlin sysroot and GCC library directory.

The second configure attempt stopped because GTK's pkg-config chain
needed `shared-mime-info.pc`. Staging that authenticated Debian input
resolved the dependency. The completed configuration found GTK 3,
Wayland, X11, D-Bus, ALSA, PulseAudio and the WASI C and C++ toolchains.
The clean preparation and configure recipe also passed from the locked
inputs in a fresh workspace. A corrupt source archive and a corrupt
base ABI archive were each rejected without publishing an output
directory.

## Final linker correction

The first full compilation reached the `libxul.so` link. Debian's
`libdbus-1.so` development symlink pointed to an absolute path.
That path resolved outside the staged sysroot, so LLD picked the
static archive and rejected its non-PIC relocations. Preparation now
rewrites the absolute target development symlinks relative to the
staged sysroot. A shared-object probe linked with LLD then recorded
`libdbus-1.so.3` as a dynamic dependency. The updated preparation
passed in a fresh workspace and the incremental offline build linked
and packaged Firefox successfully. The result was recorded from
`main` revision `fd57f6553e69987d363b7163296e9067cac1f06c` (tree
`348838bd7f208fbe59e048e22e17ca7b5717025d`) with the symlink correction.

## Browser and guest evidence

The local package identifies itself as Firefox 153.8.0 ESR, build ID
`20261204000000`. The launcher requests `/lib64/ld-linux-x86-64.so.2`.
The inspected ELFs require up to `GLIBC_2.44` and `GLIBCXX_3.4.31`,
with packed relative relocations. The
[Mozilla binary](2026-12-04-firefox.md#build-evidence) required up to
`GLIBC_2.17` and `GLIBCXX_3.4.19`. The target loader resolved GTK 3
and the shared D-Bus library inside the staged overlay.

```text
91ee72a1297bac48c968d687f54c40c919c839e62061ff83eab7c6ce63e71b71  firefox-153.8.0.en-US.linux-x86_64.tar.xz
84e9a3f3250f8fbcb3a0a7f3c0e9397a69af2e49e4716ecb783e06b869e70d52  runtime.tar
```

The package was 77,563,848 bytes and the guest overlay was 341,309,440
bytes. The guest used the same checksum-verified native ISO, OVMF, TCG
and 2 GiB allocation as the upstream-binary trial. It booted with no
disk or network adapter. Field Notes and both glibc ABI probes passed.
Firefox rendered the local HTML page to a 4,936-byte, 320×200 PNG
as UID 1000 from a fresh profile.

The new overlay assembly staged the known upstream browser with the
source trial's target library set. QEMU TCG and OVMF passed Field
Notes, the dynamic ABI probes and the upstream browser's 320×200
local screenshot check as UID 1000. The regular upstream-binary
builder still produced the byte-identical overlay from the previous
checkpoint. The 27 engine tests and four offscreen desktop checks
passed.

## Next step

The source build covers one completed local build and the same
offline rendering workload as the Mozilla binary. A second full
build, windowed Firefox, online browsing, hardware acceleration and
sandbox qualification remain open. P01-T06 remains **IN_PROGRESS**.
Start the next application gate by locking a separate upstream
x86-64 application binary, then inspect its loader and library
requirements before running an offline guest workload.
