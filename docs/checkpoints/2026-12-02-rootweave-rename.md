# RootWeave naming and rollout

**Date** · 2026-12-02\
**Starting revision** · `8fef23b2e509172f91651c8cf2ab85acd1162701`

The owner adopted RootWeave for the independent distribution and workspace
tools ([IDEA-015](../IDEAS.md#idea-015--rootweave-name)). The canonical
repository is [opbsd/RootWeave](https://github.com/opbsd/RootWeave). Its About
description reflects the distribution's goals of user control, customization,
transparent changes, and reversible experimentation.

The rename covers the `rootweave` Python package, command and data directory,
the Qt application and desktop launcher, the native and Arch preview profiles,
guest identity and boot labels, native builder options and cache, CI artifacts,
and the documentation. The catalog format remains readable. Follow the
[workspace instructions](../../README.md#run-on-linux) when reopening catalogs
from an earlier build. The local sample and its catalog were moved together
and reopened under the new default path.

The [historical Arch/Plasma prerelease](https://github.com/opbsd/RootWeave/releases/tag/v2026.11.30)
has an archival title and filename. Its original ISO bytes and published
digest are preserved. Historical Git revisions and their checksums remain
available for reproducing prior results.

## Verification

- Source and UEFI checker revision `5689cb9caac721dff36b8688155a84519bb9199f`.
- The module entry point printed `RootWeave 0.1.0`, and all 27 engine tests passed.
- Four desktop workflow checks passed on offscreen Qt and four on KDE/Wayland
  with the generic Qt platform theme. The first offscreen run stalled in a
  dialog with the host's default theme and was stopped before the retry.
- The Arch package built with `makepkg`. Its extracted launcher reported
  `RootWeave 0.1.0`, and its desktop ID matched the Qt application.
- The tracked path and content audit found no earlier project name. Shell
  syntax and desktop-file validation passed for the renamed entry points.
- The native ISO built from all seven verified sources. The ISO and EFI
  volumes are labeled `ROOTWEAVE`, and the ISO passed its SHA-256 check
  (`2e1f6b2d8e12d8e12ffb3034d20196701a2c9ac2e7208721f754004975552c92`).
  QEMU 11.1.3 booted the image through UEFI and confirmed the guest account
  and hostname, OS metadata, and the Field Notes workflow. The new name was
  present in the prompt and kernel version. The renamed Archiso profile
  passed static checks. A fresh Archiso image was outside this verification run.
- The GitHub API returned the new repository name and description. The local
  repo's `origin` points to the new canonical URL.
- The [integration pull request](https://github.com/opbsd/RootWeave/pull/9)
  has the reviewed diff and linked GitHub Actions results.
- The [first CI push with the recorded local results](https://github.com/opbsd/RootWeave/actions/runs/46910939014)
  passed the desktop and engine tests. The native and bootstrap jobs timed out
  connecting to the BusyBox download host. The source lock now points to the
  Buildroot mirror. Its BusyBox release archive matches the original SHA-256.

## Next step

Resume P01-T06 using the procedure in
[STATUS.md](../../STATUS.md#next-actionable-task).
