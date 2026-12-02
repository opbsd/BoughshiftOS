# 2026-12-01 · Native build tree reuse and recovery

[Previous checkpoint](2026-12-01-native-normalization.md) · [Phase 01](../phases/01-independent-core.md) · [Current status](../../STATUS.md)

## Source and scope

The local checkout advanced from `ef7368992a574cdecba01a9437bb2f7a6cb16514` to
the head of Shonnino's [PR #5](https://github.com/opbsd/RootWeave/pull/5),
`3d2c5d97c3b2f43c7679d6c4958116d52e07a269`, on a P01-T03 branch. The
previous head is an ancestor. The native normalization is pending review
on GitHub. Both native and desktop jobs passed for the PR head.

The P01-T03 builder is `tools/build_native.sh` blob
`05ff7bf4915c8f172a2c46d8b81aba92cd817a87` applied to that head.

## Build tree policy

The build directory has a serialized, disposable `build-tree/`. The builder
records a fingerprint after completing the image and its output metadata.
The key covers the builder, source lock, native configuration, work and
checkout paths, build identity and epoch, selected build variables and
tracked executable contents. It records no raw environment values on disk.
Guest files are staged again on each invocation.

The builder checks the downloads before marking the tree incomplete. If a
completed key matches, Make can reuse generated files. A changed or
incomplete tree is recreated from the checksum-verified downloads. A
previous layout can contain a CPython Makefile with an absolute `VPATH`.
The managed tree has its own layout and leaves those older files in place.
The native rebuild flag forces a fresh tree after changes to host
headers, libraries or other inputs outside the fingerprint.

## Host and checks

Arch Linux x86-64 on kernel `7.3.6-arch1-2`, GCC `16.2.1`, binutils
`2.47`, GNU Make `4.4.1`, xorriso `1.5.8.pl02` and six build jobs.
The host reused the private Arch `bc` and `mtools` executables listed in
[P01-T01](2026-12-01-native-reproducibility.md#frozen-source-and-build-controls).
Local logs and images are archived under
`~/.local/state/rootweave/archive/pre-rename-builds/p01-t03/`.
The shared download cache was read only for setting up isolated copies.

The ISO downloaded from the
[PR head push](https://github.com/opbsd/RootWeave/actions/runs/46746088896)
passed its SHA-256 check
(`4729cd7729eb70bf6c40f80c372a02f978d074e326c84361e2b90892244d5405`).
Two KVM boots timed out before the serial prompt. TCG passed UEFI, UID 1000
and Field Notes with the same ISO. That leaves the intermittent KVM startup
issue with P01-T08.

The 27 engine tests and four offscreen desktop checks passed. The builder
refused an unmanaged directory, a symlink in the managed tree's place and an
output path inside the managed tree. A sentinel in the unmanaged directory
survived. A nonblocking lock attempt also confirmed that an active builder
held its build directory.

## Cold and warm builds

A cold run took about 10 minutes and the unchanged run took 96 seconds.
The second printed `Reusing the native build tree`. The two ISOs passed
their checksums and the cold ISO passed UEFI, UID 1000 and Field Notes with
TCG and KVM. The archived CPython Makefile placed next to the new managed tree
retained its original checksum and absolute `VPATH`.

```text
373dcd309fed213c69b4767dd0169ab1c6de38c05d8c03fd5f7ce4b374289cbb  bzImage
4756b1bdcf9ea09f7566cc3462724d75fc81d5b8648895ea6df9db58a1126075  initramfs.gz
6f290778cc7cb6013d3563f723745a50a764ab76967aa57d44ce8c11246490fa  initramfs.cpio
72ef2de79e2b3b9f6318fff0a125c798108f8fb80b5e1e2be00a3af7b4f779eb  efi.img
557d5767fd81d52779560b188d6656741f19ba4e65da92c7f31bc4c3a1504f5b  outer.iso
```

In each run the extracted EFI executable matched the kernel and the
compressed initramfs expanded to the recorded CPIO archive.

## Input selection checks

The test bound four disposable copies of the saved successful tree state
at the same work path in private mount namespaces. A control reused the
tree and kept a sentinel. Altering `CFLAGS`, replacing `as` with a
byte-different copy reporting the same version, and requesting a force
rebuild each selected a clean tree and removed the sentinel. These three
variants were stopped after verifying the cache decision. They did not
produce images.

## Changed patch and interruption

A private copy of `musl-regcomp.patch` adds a test comment to a line in
`src/regex/regcomp.c`. Its SHA-256 changes from `0cf0090a` to `2fe1544b`.
A private mount namespace substituted the modified source lock at the
same checkout path, with the replacement patch in a separate download
cache. The builder selected a clean tree, applied the revised patch,
and wrote an ISO that passed the checksum and offline UEFI, UID 1000 and
Field Notes on TCG. The build took 7 minutes and 40 seconds.

```text
00d126af7f2f7cc3c4bd9ff9d68637de7da6c12137d2ff529370351a1b553902  bzImage
5991a51356c2342747538d20a824ffb7849982b9871a6fc600bca160ec6c5799  initramfs.gz
79aa49d7ac6ae5035f72a988631ad6ff21eacf7f976dc7ba8da260eaa4574bf0  initramfs.cpio
399ccd7fc1f2faed4cf72d79c7be12ab1e0eb42fcf678c67ed144c0962172761  efi.img
b888c76d0b6731532b240f4ce5658ac765e36b455b8d468966c07e48d2b4e3a7  outer.iso
```

The next run reused this tree and entered Make. The test sent `SIGKILL`
to the entire build process group. Its state file was empty afterwards,
and the last successful ISO was still present. A retry with the same
inputs started with a clean tree. The retry took 7 minutes and 35 seconds,
matched the changed-input build at all four stages, and passed the checksum
and TCG UEFI, UID 1000 and Field Notes checks. Both private download caches still
matched their seven lock entries, and all test inputs stayed in ignored
local files. An initial namespace attempt lacked usable device files.
The successful commands used `--proc /proc --dev /dev` with Bubblewrap.

## Handoff

The implementation and verification procedure are in
`tools/build_native.sh`, `system/native/README.md` and `docs/TESTING.md`.
The cache policy covers process interruption. Host package changes outside
the fingerprint and power-loss durability have no verification here.
Physical hardware, Secure Boot and desktop Wayland were outside this check.

P01-T04 starts with
`rg -n 'build-info|Verified source|actions/cache' tools/build_native.sh .github/workflows/checks.yml`.
Compare the currently published metadata with the source lock and the host
inputs above, then test verification failures in a disposable cache.
