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

## Overlay controls and next step

The new overlay assembly staged the known upstream browser with the
source trial's target library set. QEMU TCG and OVMF passed Field
Notes, the dynamic ABI probes and the upstream browser's 320×200
local screenshot check as UID 1000. The regular upstream-binary
builder still produced the byte-identical overlay from the previous
checkpoint. The 27 engine tests and four offscreen desktop checks
passed.

The full source build is in progress. Run `tools/run_firefox_source.sh
"$workspace" build -j 7` on a prepared workspace, then package the
browser and follow the [source trial procedure](../TESTING.md#source-built-firefox-abi-trial)
to inspect and boot the resulting overlay. The source-built browser
rendering result remains open in P01-T06.
