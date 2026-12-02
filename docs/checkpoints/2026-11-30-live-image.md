# 2026-11-30 · UEFI live image

[Previous checkpoint](2026-11-30-arch-package.md) · [Roadmap](../../ROADMAP.md)

## Live image milestone

The Archiso profile started Plasma Wayland and the desktop prototype
as the regular live user. The live overlay has a 1 GiB limit. The first test image
stopped at systemd's timezone prompt. The verified image sets UTC and starts
the session automatically. [Build and VM instructions](../../system/archiso/README.md)

- The 2026-11-30 x86-64 image was built under `dist/live/`.
- Size 1,755,371,520 bytes.
- SHA-256 `0c7d524f1635e68d0b80aedf7404c33934375269d8e9f9e073cbb732d0763e82`.
- Archiso `92-1`, Linux `7.3.6.arch1-2`, Plasma `6.8.3-1` and the desktop prototype `0.1.0-1`.
- The adjacent evidence directory contains the 638-package manifest, build command,
  source profile archive, UEFI boot layout, build log and VM screenshots.
  The archived profile and build script were checked against the workspace source.

## Verification

- Built in a disposable Arch VM from a signature-verified Arch image. Resumed
  ISO generation from the same Archiso work directory after the build session
  disconnected. Verified the SHA-256 after transferring the result and read
  the UEFI boot catalog and embedded package manifest.
- Booted the resulting image using x86-64 QEMU/KVM, EDK II UEFI firmware and
  4 GiB of RAM. The offline VM had no network adapter or hard disk. It reached
  Plasma Wayland and opened the prototype as UID 1000.
- Used keyboard and mouse in the guest to check only `style.css`, prepare the
  trial and open it in Dolphin. Firefox rendered the newer Main headline with
  the dark stylesheet from the branch. Apply listed and copied only
  `style.css`. Undo restored the original CSS.
- The four desktop checks passed against the package in the offline guest
  using the Qt offscreen backend. They verified the exact Main and trial
  contents, the exclusion of the palette note and generated output, stale
  trials and recovery. The 11 engine tests also passed on the build checkout.
- The guest played a test tone through PipeWire and the emulated audio device.
  A separate VM with restricted virtual networking connected its wired
  adapter through NetworkManager and obtained `10.0.2.15/24` via DHCP.

## Remaining work

The build and source commits are local. Verification covered QEMU with Secure
Boot disabled. The build reported possible missing firmware for some storage
controllers. Physical hardware and the installer remain future milestones.

For the next checkpoint, create a disposable project with realistic nested
paths, binaries and ignored metadata. Measure full-copy branch and trial cost
on the development filesystem, then exercise external edits and interrupted
writes on that fixture.
