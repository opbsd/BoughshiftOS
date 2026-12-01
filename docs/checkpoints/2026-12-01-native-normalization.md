# 2026-12-01 · Native build normalization

[Previous checkpoint](2026-12-01-native-reproducibility.md) · [Phase 01](../phases/01-independent-core.md) · [Current status](../../STATUS.md)

## Source and scope

P01-T02 started from `main` at `65e6658a141cfa809997217f9374b871af6f0129` on
the local branch `shonnino/p01-t02-reproducibility`. At the start there were
no open PRs, and no remote branch changed the builder after that revision.

The tested candidate is the base with one changed file. Its Git tree is
`5b712a92d83c4b6c37ce61c3b4b8cb44710e28ba`, and `tools/build_native.sh` is
blob `793b93c5475b08d12e3af0081256c201128fbc3e` with SHA-256
`83505afbdae8ac32aff980d98fc9cb93146750209db4927e3ffc9519bc8903fd`.
This is the first candidate. It was uncommitted when tested. A variation
build then found the time zone dependency, and the
[final candidate](#final-candidate) adds one line. The documentation in this
handoff does not enter the image. The source lock, kernel
and BusyBox configurations, rootfs and VM runner are unchanged.

## Change

- xorriso receives `-uid 0 -gid 0` and `--set_all_file_dates` with the UTC
  form of `SOURCE_DATE_EPOCH`.
- CPython is configured through a path relative to its build directory.
  The absolute path had reached the executable through `__FILE__` and
  the `VPATH` macro in `getpath.c`. Both now hold
  `../sources/Python-3.14.10`.
- The build fails if either stripped guest executable contains the work path.
- The final candidate exports `TZ=UTC` beside `LC_ALL=C`.

## Host

Ubuntu 24.04.5 LTS under WSL 2, kernel `6.18.58.1-microsoft-standard-WSL2`,
x86-64, Intel Core i5-10400F, 12 threads, 7 GiB of memory visible to WSL, ext4, 944 GB free
at the start. Builds ran as UID/GID 1000 with umask 022.

GCC `13.3.0-6ubuntu2~24.04.1`, binutils `2.42-4ubuntu2.10`, glibc
`2.39-0ubuntu8.12`, make `4.3-4.1build2`, libelf-dev `0.190-1.1ubuntu0.2`,
Bash `5.2.21-2ubuntu4`, Bison `2:3.8.2+dfsg-1ubuntu0.24.04.1`, Flex
`2.6.4-8.2build1`, bc `1.07.1-3ubuntu4`, rsync `3.2.8-0ubuntu0.24.04.1`,
tar `1.35+dfsg-3ubuntu0.4`, xz-utils `5.6.1+really5.4.5-1ubuntu0.4`, bzip2
`1.0.8-5.1ubuntu0.1`, gzip `1.12-1ubuntu3.2`, patch `2.7.6-7build3`, curl
`8.5.0-2ubuntu10.16`, util-linux `2.39.3-9ubuntu6.6`, dosfstools
`4.2-1.1build1`, mtools `4.0.43-1build1`, xorriso `1:1.5.6-1.1ubuntu3`
with libisofs `1.5.6.pl01-1.1ubuntu2`, QEMU `1:8.2.2+ds-0ubuntu1.18`, OVMF
`2024.02-2ubuntu0.10`. cpio `2.15+dfsg-1ubuntu2.1` was extracted into a private
directory for inspection and was not on the build path. No host packages
were installed.

## Commands

The candidate tree was extracted once with `git archive`. Each build ran
with new work and output directories and an explicit environment.

```sh
env -i HOME="$HOME" PATH=/usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin \
    LC_ALL=C TZ=UTC JOBS=8 SOURCE_DATE_EPOCH=1795996800 \
    BOUGHSHIFT_NATIVE_BUILD_DIR="$run/work" source/tools/build_native.sh "$run/out"
(cd "$run/out" && sha256sum -c SHA256SUMS)
python3 tools/run_native_vm.py --check --log "$run/serial.log" \
    "$run/out/boughshift-native-0.1.0-x86_64.iso"
```

## Clean pair

A ran from 19:55:38 to 20:03:00 UTC and B from 20:03:00 to 20:10:40 UTC.
Both verified all seven sources and their own `SHA256SUMS`. All four stages
match byte for byte, including both initramfs representations.

```text
Builds A and B (identical)
6ea773ff3b592234817db7e3d03b497c2a0026ceba68d7e45656acf5fda5abb4  kernel.bzImage
defc942b740c705ec779a3acb9718ddd832122082a96811a32511e19a59f4da3  initramfs.gz
7f8cd2f69976846c3df10cfcd5b043398029422798e2691f5cf0a4556dc30c55  initramfs.cpio
298e7679de3dff784315e51df5b346d0b799fcad82e9eae0e19a1d1758a8470b  efi.img
4729cd7729eb70bf6c40f80c372a02f978d074e326c84361e2b90892244d5405  outer.iso
```

Each gzip payload decompressed to its CPIO archive, and each `BOOTX64.EFI`
equals its `bzImage`. `boot-layout.txt`, `build-info.txt` and `busybox.config`
match. `kernel.config`, an auxiliary output outside the image, differs
because `CONFIG_INITRAMFS_SOURCE` records the work path and a random
staging name.

## CPython

A clean build of the unmodified base on this host (ISO
`bce69a1aa9f5d9e738e31c5c1ac05f83122a457e076369aaeea630b6b0d5e83e`)
contained 40 copies of its work path in the stripped executable. The
candidate contains none. Both are static. The candidate executable,
SHA-256 `e6cd61526fa3515bee5d582c23011ab2f25c4248d1c79ac251f729ee183441eb`,
is identical in A and B. It lists the same 85 built-in
modules as the base executable, completed a set of standard library imports on the host and passed
Field Notes during the build and in the guest. zlib is absent from both. The
unstripped build product keeps the path in debug data, which strip removes.

## ISO control with a fixed payload

The base EFI image was repacked with the base and normalized invocations.

- Two base repacks two seconds apart differed in 13 bytes. A repack
  through a user namespace mapping UID/GID to 1001 differed from the first
  in 29, which is 13 timestamp and 16 ownership bytes.
- Normalized repacks with separate timestamps, with UID/GID 1001 and with
  `TZ` set to UTC, Europe/Rome and America/New_York all produced
  `ce01f2d06f89af0ba7b80f115033d9a1f7db661fbc43b56986293d02a9a3e22d`.
  Files read as `0:0`, dated 2026-11-30 00:00 UTC. The extracted EFI image
  matched its input. A non-midnight epoch, 1795999999, gave the expected
  00:53 UTC and equal bytes in three time zones.
- Repacking the candidate EFI image reproduced the A/B ISO digest, also with
  UID/GID 1001 and with `TZ=America/New_York`.

## Variation builds

Two further clean builds used a longer work path, `JOBS=12` and a user
namespace mapping the same user to 1001:1001.

- **D**, with `TZ=UTC`, matched A at all four stages.
- **C**, with `TZ=Europe/Rome`, differed. Its ISO digest was
  `06c9433c18a5aeaf310d5a613ebd741aa2dccadbc0321b9729ee984625d72c9a`.
  The first diverging stage is the initramfs, with 4 bytes, all in
  `bin/busybox`. BusyBox's `scripts/kconfig/confdata.c` applies `localtime` to
  `SOURCE_DATE_EPOCH`, so the banner reads `01:00:00 CET` in place of
  `00:00:00 UTC`. CPython matched. Since D differs from C in `TZ` (and
  its directory letter), the time zone accounts for the result. This is
  [BSH-024](../KNOWN_ISSUES.md#bsh-024).

## Final candidate

The final candidate tree is `09b5d9e22068c79bbfc80d68a135c202360b5cd9`, and
`tools/build_native.sh` is blob `57f166fb2f475ef477f8f3acad9c3015a81eeaed` with
SHA-256 `71a62b421cb0c649332f33b3be478a5804a5d97c603bac6addbd5046414e300b`.
It adds `export TZ=UTC` to the first candidate. Three clean builds used new
work and output directories.

- A (20:34:33 to 20:42:44 UTC) and B (20:42:44 to 20:50:27 UTC) used the
  clean-pair environment.
- C (20:50:27 to 20:57:54 UTC) used a longer work path, `JOBS=12`, a
  user namespace with UID/GID 1001 and a caller `TZ=Europe/Rome`.

All three match at every stage and equal the digests listed for the clean pair
above, including the ISO
`4729cd7729eb70bf6c40f80c372a02f978d074e326c84361e2b90892244d5405`. Each gzip
payload decompressed to its CPIO archive, each EFI executable equals its kernel
and each ISO passed its `SHA256SUMS`. Each ISO also passed the UEFI and
Field Notes check on the first attempt. The serial logs have SHA-256
beginning `248a9dca`, `e8247e37` and `aa2417cd`. The engine tests passed again.

## CI

The change was committed as `aab13e8866d85541bdd08ca35bf89455a1e9b9d3` and
opened as [PR #5](https://github.com/opbsd/BoughshiftOS/pull/5). The
[push](https://github.com/opbsd/BoughshiftOS/actions/runs/46744438405) and
[pull request](https://github.com/opbsd/BoughshiftOS/actions/runs/46744452969)
runs passed the engine, desktop, native image and UEFI checks on the
Ubuntu 24.04 runner. Both downloaded ISOs passed their checksums and equal
the WSL ISO byte for byte. The runner reports GCC `13.3.0-6ubuntu2~24.04.1`,
the same compiler package, with the runner's own build path and job count.

## Boot

A and B passed `tools/run_native_vm.py --check` on the first attempt, as did
the normalized fixed-payload repack. Each reached UEFI, UID 1000 and
`BOUGHSHIFT_NATIVE_CHECK_OK` after Field Notes Apply and Undo.
`/dev/kvm` was usable by the user, so the runner selected KVM. Firmware was
`/usr/share/OVMF/OVMF_CODE_4M.fd`, SHA-256
`ad23261d43116abc3747d59a7837fbf578c9586a8993f4eeba064cd07eccb083`.
No disk, no NIC, Secure Boot off. Separate serial logs were kept, with
SHA-256 beginning `27f5298d` for A and `07766fdf` for B. C and D of the first
candidate were not booted. The final candidate used the same runner, firmware and
accelerator choice for its three boots.

All 27 workspace engine tests passed with the system Python 3.12.3.

## Failures, limits and skipped checks

- A work tree made by an older builder keeps its CPython Makefile with the
  absolute path. Building the base tree again with the candidate fails with
  `Build path found in .../usr/bin/python3`. Use a new build directory once.
  The broader invalidation policy is P01-T03.
- The claim covers the WSL host and the Ubuntu 24.04 CI runner, which share
  compiler version 13.3.0. Different compiler versions were not compared, and
  the Arch host was not rerun. The earlier Arch digests were not expected to match.
- TCG, physical boot, Secure Boot and the desktop checks were not run.
  The KVM startup timeouts recorded on Arch did not occur in these six
  boots, which does not explain them.
- Logs and ISOs remain on the build host, in the ignored `dist/p01-t02/`
  directory of the checkout. They are not in Git.

## Handoff

Affected files are `tools/build_native.sh`, `STATUS.md`, `ROADMAP.md`, the
Phase 01 plan, `docs/KNOWN_ISSUES.md`, `docs/TESTING.md`,
`system/native/README.md` and this checkpoint. shonnino authorized the commit, push and
pull request on 2026-12-01. The merge is left to opbsd.

First step for the next session: after a check of Git, the pull request and
overlapping work, start P01-T03 with an isolated cold, warm and changed-input
build, beginning from the stale Makefile case above.
