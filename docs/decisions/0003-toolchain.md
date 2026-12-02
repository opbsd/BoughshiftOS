# ADR-003 · Toolchain and self-hosting

**Status** · Accepted for x86-64 bootstrap experiments.

## Context

The serial ISO uses the build host's GCC and binutils with a musl wrapper.
The host compiler can report a glibc tuple even when the guest executable
links statically against musl. Host tool versions affect build output.

## Decision

Use the digest-pinned Debian Bookworm Buildpack image as the build and
compiler host for bootstrap experiments. Its native tuple is
`x86_64-linux-gnu`. Use the locked Bootlin x86-64 musl SDK as a binary
seed. Its cross compiler targets `x86_64-buildroot-linux-musl` and uses
GCC 15.3.0 and GNU binutils 2.45.1. The seed wrapper, compiler, assembler,
and linker run against the pinned host's glibc. The seed supplies their
compiler support libraries and a target GCC runtime that includes static
`libgcc`, `libgcc_eh`, and the GCC startup objects.

For each trial, stage inputs by checksum and create a fresh target
sysroot. The recipe removes the seed's bundled target sysroot, passes
`--sysroot` explicitly, exports the locked Linux x86 UAPI headers, and
rebuilds the patched musl from the preview lock. In this trial
`usr/include` holds the target headers and `usr/lib` holds static musl
libraries and libc startup objects. Build with the target GCC/binutils and
record header dependencies and linker inputs. Host GCC builds the Linux
and BusyBox helper executables. The builds run with an offline network
namespace and read-only project and input mounts.

For P01-T06, use one separately locked compiler/sysroot combination per
candidate ABI. Record each compiler's own target tuple and architecture,
glibc or musl version, headers, loader path, libraries, and observed symbol
requirements. For glibc begin with an x86-64 GNU/Linux target
(`x86_64-linux-gnu` or the seed's vendor-qualified equivalent). Validate
the dynamic interpreter and libraries in that target's userspace. Keep
C and C++ runtime inputs explicit and qualify each architecture and
multilib combination separately.

## Alternatives

- The existing host GCC and musl wrapper has proven useful for the ISO and
  still provides the baseline. Its compiler and runtime archives track the
  contributor's host.
- A packaged cross SDK gives an isolated, named compiler target and
  auditable inputs at low initial build cost. The compiler and its runtime
  still originate with the seed publisher.
- Building GCC/binutils or LLVM and their runtimes from locked sources would
  give the project control over seed updates and rebuilds. It requires its
  own bootstrap and runtime evidence. GCC/binutils fit the existing GNU
  build recipes. LLVM remains a candidate for later comparison.

## Self-hosting milestones

1. **VERIFIED · P01-T05.** Rebuild the static sysroot and a native
   component using a pinned external seed. Compare artifacts from two
   clean runs, inspect linker inputs, and exercise the binaries in the
   target guest.
2. **IN_PROGRESS · P01-T06.** Measure the desktop ABI candidates in their own
   target sysroots, including dynamic linking, and select the supported ABI
   with the [desktop validation matrix](0002-libc.md#validation). The first
   [dynamic glibc trial](../checkpoints/2026-12-03-desktop-abi-probes.md) uses
   the runtime and headers staged from a separate locked SDK.
3. **TODO · P02-T06.** Use locked toolchain sources to rebuild part of the
   toolchain and a package with the native stack in a disposable guest.
   Record the remaining seed and host dependencies and the results.
4. **DEFERRED.** Evaluate a complete native compiler, runtime and base
   rebuild with the native toolchain. Compare builds from documented
   seeds before extending any self-hosting claim.

## Validation and limits

The [verification procedure](../TESTING.md#isolated-musl-bootstrap) and
[P01-T05 checkpoint](../checkpoints/2026-12-02-bootstrap-toolchain.md)
record the recipe, reproducibility checks, measured dependencies, and
guest run. The bootstrap check covers static x86-64 musl. The container
shares the caller's Linux kernel. The preview ISO, CPython, dynamically
linked applications and a source rebuild of the seed are outside this
decision's verification. The preview build continues to use its existing
host toolchain.

[Bootlin x86-64 seed releases](https://toolchains.bootlin.com/releases_x86-64.html)
· [Debian Buildpack image](https://hub.docker.com/_/buildpack-deps)
· [GCC sysroot configuration](https://gcc.gnu.org/install/configure.html)
