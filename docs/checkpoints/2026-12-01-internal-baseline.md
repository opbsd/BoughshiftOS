# 2026-12-01 · Integrated internal baseline

[Previous checkpoint](2026-12-01-transaction-recovery.md) · [Roadmap](../../ROADMAP.md) · [Current status](../../STATUS.md)

## Integrated source

The owner delegated integration decisions. The two merge commits preserve
the review history on `main`.

- [PR #1](https://github.com/opbsd/BoughshiftOS/pull/1) merged as
  `7d1bfb2446d18fd7a7a14b327b9b1f77160f74c0`. It preserved the verified
  native tree `02b239004f332c01e77f5dfd0ebeadaef15dbbbb` from
  `ba9d854cf3658c647287941c1963084119b94902`. Both jobs in its original
  [PR workflow](https://github.com/opbsd/BoughshiftOS/actions/runs/46527800139)
  passed.
- [PR #2](https://github.com/opbsd/BoughshiftOS/pull/2) was retargeted to
  `main` and merged as `93db178dc315911929b255d025270d3a5b12d9e7`. Its head was
  `1cfea5ebb9a6876d06f9c648ff751969b72c171b`. This brought in the review
  guard, workspace conflict and transaction changes, and project roadmap.
- The frozen internal baseline is commit `93db178dc315911929b255d025270d3a5b12d9e7` and Git tree
  `3a46f2b871d289d749bdebd070c11e80b9716353`. Later documentation commits
  can cite this snapshot for Phase 01 reproductions. Both review branch
  refs were retained.

GitHub kept the cached test merge commit from the former PR #2 base after
retargeting. The old base and the new `main` had the same tree. A fresh
local `git merge-tree --write-tree` of the new base and reviewed head
produced the exact head tree. The
[dispatched workflow](https://github.com/opbsd/BoughshiftOS/actions/runs/46661108360)
ran both jobs on that head after the base change. The final merge was
verified against the same tree. CI warned that `actions/cache@v4` and
`actions/upload-artifact@v4` target Node.js 20 and ran under Node.js 24.
P01-T04 and BSH-022 track CI dependency review.

## Verification and artifact

- The archived candidate passed 27 engine tests and 4 desktop checks per
  backend on offscreen Qt and KDE/Wayland.
- The [head workflow](https://github.com/opbsd/BoughshiftOS/actions/runs/46658848946)
  built the `boughshift-native` artifact on Ubuntu 24.04 with GCC 13.3.0
  and `SOURCE_DATE_EPOCH=1795996800`. Its ISO
  `boughshift-native-0.1.0-x86_64.iso` passed the published checksum
  `309c308e4eb5eeac637c92ced5e2ce9ff8a36159066a700d2022f56e1265ba4b`.
- An independent local QEMU/KVM and OVMF boot of the downloaded ISO verified
  UEFI, UID 1000 and Field Notes with no disk or network attached. Apply
  selected only CSS. Undo restored it and preserved the Main headline and
  route. The serial transcript ended with `BOUGHSHIFT_NATIVE_CHECK_OK`.
- The [transaction checkpoint](2026-12-01-transaction-recovery.md) records
  both real ENOSPC scenarios on a disposable disk. The native ISO is a
  serial preview. Physical boot, Secure Boot, the native graphical desktop
  and installation remain unverified. Phase 01 still owns reproducibility.
- The tracked `.directory` is retained as a KDE folder presentation
  preference. The historical Arch prerelease remains linked from the
  project documentation and keeps its original description and asset.

## Licensing disposition

The project selected [MIT](https://opensource.org/license/mit) for
project-authored code and documentation, subject to confirmation of
permission for the existing contributions. MIT permits downstream reuse
and modification with the license and copyright notices retained. GitHub
attributes contributions to two distinct accounts and contributor consent
is pending. P00-T07 remains open and the repository has no project license declaration
for the original project code.

The native build installs upstream notices for the locked Linux, BusyBox,
musl and CPython inputs. Their terms continue to apply independently. Linux
and BusyBox carry GPLv2 terms. The native and historical Arch images still
need component-by-component attribution and corresponding-source records
under P12-T01. The historical release page lists one ISO asset. The build
profile and release metadata alone leave the full historical package source
inventory unverified. See [GPLv2 section 3](https://www.gnu.org/licenses/old-licenses/gpl-2.0.en.html).

## Resumption

P00-T06 and P00-T08 are verified. The licensing disposition allows internal
development to proceed. Start P01-T01 from the frozen source, with two
clean work and output directories, identical host tools and a fixed
`SOURCE_DATE_EPOCH`. Use the
[reproducibility procedure](../TESTING.md#reproducibility) to compare the
kernel, initramfs, EFI and outer ISO. P05-T03 remains the next task on the
workspace track.
