# 2026-12-01 · Native clean-build comparison

[Previous checkpoint](2026-12-01-internal-baseline.md) · [Phase 01](../phases/01-independent-core.md) · [Current status](../../STATUS.md)

## Frozen source and build controls

The experiment used one `git archive` of commit
`93db178dc315911929b255d025270d3a5b12d9e7` and tree
`3a46f2b871d289d749bdebd070c11e80b9716353`. The uncompressed tar SHA-256 was
`efa40f02a4ce6c8d1f316ebeca41e558d3db2eb45e5e9c0acf8db3ed7203f69a`.
The archive was extracted once to `source/`. Build A used `a/work` and
`a/out`, and build B used `b/work` and `b/out` under the same scratch root.
Both directory pairs were absent at launch. Both runs used UID and GID
1000, `JOBS=8`, `SOURCE_DATE_EPOCH=1795996800`, `LC_ALL=C`, and `TZ=UTC`
in a cleared environment with an explicit tool path. Each build verified
all seven inputs from the [frozen source lock](../../system/native/sources.lock)
against a shared download cache. Extracted sources, build products, and
staging trees were created afresh for each run.

The host was x86-64 Arch Linux on kernel `7.3.6-arch1-2` and ext4.
The installed tools included GCC `16.2.1+r23+gd564253eb6c8-1`,
binutils `2.47-4`, glibc `2.44+r78+gfcfb867c58ab-1`, GNU Make `4.4.1-3`,
libelf `0.197-1`, Bash `5.3.20-1`, Bison `3.8.2-8`, Flex `2.7.9-1`,
rsync `3.5.2-3`, GNU tar `1.35-5`, xz `5.8.4-1`, bzip2 `1.0.8-6`,
gzip `1.15-1`, util-linux `2.42.4-1`, dosfstools `4.2-5`, xorriso
`1.5.8.pl02` (Arch libisoburn `1.5.8.2-1`, libisofs `1.5.8.2-2`,
libburn `1.5.8-1`). The Arch packages for bc `1.08.2-1` and mtools
`1:4.0.50-1` were extracted into a private tool directory ahead of
`/usr/bin`. No host packages were installed for this experiment.

Before the test, GitHub had no open pull requests. The two retained review
branches were ancestors of `main`, including shonnino's
[native verification changes](https://github.com/opbsd/RootWeave/pull/1).
GitHub listed no forks of the repository.

## Clean build results

Build A ran from 14:12:49 to 14:18:08 UTC. Build B ran from 14:18:08 to
14:24:02 UTC. Both verified their generated `SHA256SUMS`. SHA-256 differed
at all four stages, including both representations of the initramfs.

```text
Build A
a2179f8837189fc258463aac3664773ab9dd22849053ff8754f491508f81761c  kernel.bzImage
c73d2ea26648baf806c3c37bbc0c0a779170c7704a63615d7f53cd7c8b69ac34  initramfs.gz
d79b441969d3a299e123ad0c68a7e2792eccf80154742e18eb4565d9fb2c0b96  initramfs.cpio
fee93a59a13f66be2acb11ac2c9580fed8454a3329f0432356f7b4136c3ce781  efi.img
3c07c02df5926c6aa3c00d28cd180e7141be08e71ef07ba9389013866c61a4b9  outer.iso

Build B
79e6c57518e436e9aa8488b5e162d1da8cbaed0d0935663a2f31c609fe3fd185  kernel.bzImage
15cf9a21baafe7e6481c271f7e0eae98d1f4b3a566319130524b9efd468f9602  initramfs.gz
7078a38fcc235db9911cc5c2dfc666b4d38bcc20889f9b82aae4316b0ac9a043  initramfs.cpio
019821ca2229f53b4b01b81cb55437a8476dc93d5d1e1c315c9b7342256f08c5  efi.img
145311b1f171d8c3636650e0928767a64739fd73e43f56dbc81426a0198f92dc  outer.iso
```

- Each 9,585,664-byte `bzImage` contained its corresponding gzip initramfs.
  The extracted `vmlinux` files differed in the gzip archive, its recorded
  compressed size and the GNU build ID. Masking the archive leaves 21
  changed bytes, consisting of the 20-byte build ID and one size byte.
- Each gzip archive decompressed to its own 20,887,552-byte CPIO archive.
  Gzip sizes were 6,524,945 and 6,524,946 bytes. The raw archives differed
  at 40 byte offsets.
- Each 17,974,272-byte FAT16 image contained a `BOOTX64.EFI` identical to
  its corresponding `bzImage`. All 4,434,388 differing FAT image bytes were
  inside that file. FAT metadata, allocation and remaining bytes matched.
- Each ISO was 18,352,128 bytes, with the EFI extent starting at LBA 34.
  The 4,434,414 differing ISO bytes consisted of the EFI differences
  and 26 outer ISO directory and Rock Ridge timestamp bytes. The volume
  creation and modification fields and El Torito layout matched.

## Work-path variation in the clean pair

The raw initramfs archives each contain 711 entries in the same order, all
owned by `0:0` and dated at epoch `1795996800`. The CPIO entry headers,
modes, IDs, names, link targets and other payloads match. The only changed
entry is `usr/bin/python3`, the stripped static CPython executable. Both
copies are 9,735,256 bytes. Each contains 40 instances of its own absolute
work prefix, including source filenames. Replacing the A prefix with the
same-length B prefix in memory reproduces the B executable byte for byte.
This isolates the work-path effect in the initramfs with no change to the
build script or artifacts.

## Clock-only ISO control

The same EFI bytes from build A were repacked twice with the baseline xorriso
command, the same staging paths and UID/GID, and the same source date epoch.
The directory and EFI file were touched at 14:18:15 and 14:18:19 UTC.
Extraction yielded the original EFI bytes from both ISOs. The volume creation
and modification fields stayed at `2026113000000000`. All 13 changed bytes
were timestamps. One was in the primary volume descriptor's embedded root
directory record, and 12 were ISO recording and Rock Ridge `TF` timestamp
bytes in the root, parent and EFI directory entries.

```text
1487075c07b9c3143ad0bbc654d73a37200935c054844bb0e8903a57d58d1583  clock-1.iso
5d8ce764a3c3bd077ddbc938dad27b92b00627954181e087d8d24725773bbbb3  clock-2.iso
```

## UID/GID variation and ISO control

After preserving build A, build C recreated `a/work` and `a/out` under
UID/GID `1001:1001` in a Linux user namespace mapping the same host user
and group. It ran from 14:24:08 to 14:29:24 UTC. Its kernel, compressed and
raw initramfs, and EFI image matched A byte for byte. Its ISO passed the
generated checksum and had SHA-256
`2304094f93fa95e8cca426aa7a074819dd2e45f4966df9192c229aa74f6ed667`.
The 42 outer ISO differences comprised 26 timestamp and 16 Rock Ridge
UID/GID bytes.

The same build A EFI payload and staging directory were also repacked with
UID/GID `1000:1000` and `1001:1001`. The latter used a Linux user namespace
mapping the same host user and group. The staging owner and time metadata
on the host matched before and after the repacks. The 16 changed bytes
were confined to Rock Ridge `PX` owners in the root, parent, boot catalog and
EFI entries. The timestamp fields matched.

An exploratory fixed-payload repack added
`--set_all_file_dates 2026113000000000 -uid 0 -gid 0` to the baseline xorriso
command. Both UID/GID contexts produced identical ISO bytes after separate
staging timestamp updates. The common ISO SHA-256 was
`fc4944400132e49345a944b25f30105d77d67312138fb7b17304603213178851`.
Its EFI image still matched build A and the UEFI/Field Notes retry passed.
This exercised packaging with a fixed input. P01-T02 still needs to
implement normalization in the build and compare complete clean builds.

## Boot and verification limits

The original A, B and C ISOs passed their first QEMU/KVM checks with QEMU
`11.1.3` and the Arch OVMF `202608-1` firmware. Each guest reached UEFI,
UID 1000 and the native verification success marker after the Field Notes Apply and
Undo checks. The guest used no disk, no NIC and Secure Boot disabled.

Additional KVM attempts on A, the first clock repack and the normalized
repack each timed out once before the shell prompt. A and the clock repack
passed subsequent TCG boots. The normalized ISO passed a KVM retry.
The startup timeouts were observed across different ISO variants and
remain unexplained. Physical boot, Secure Boot and another build host
were outside this check.

The documentation branch passed 27 workspace engine tests and four
offscreen desktop checks.

## Handoff

`STATUS.md`, `ROADMAP.md` and the Phase 01 plan advance the build track
to P01-T02. `docs/KNOWN_ISSUES.md` records the confirmed causes and
`docs/TESTING.md` documents the four-stage comparison. The build script,
configuration and source lock in the frozen revision provided the test inputs.

Start P01-T02 by applying `--set_all_file_dates`, `-uid` and `-gid` to an
isolated copy of the builder's xorriso invocation. Address the Python build
prefix next. Rebuild in two new work and output pairs and check all four
stage hashes, then boot both ISOs through UEFI and run Field Notes.
