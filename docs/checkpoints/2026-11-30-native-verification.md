# 2026-11-30 · Native UEFI verification

[Previous checkpoint](2026-11-30-live-image.md) · [Roadmap](../../ROADMAP.md)

The roadmap referred to a `2026-11-30-native-base.md` checkpoint that was never
committed. This record replaces that link and covers the native base from
evidence produced in this milestone.

## Native base

The image builds from the sources in `system/native/sources.lock` and boots
through UEFI into the Field Notes trial. Work is on the `native-verification`
branch. The `main` branch is unchanged.

Running the build on a second host type (Ubuntu 24.04) and booting the image
exposed these problems, now fixed:

- A checkout on Windows converted image inputs and scripts to CRLF.
  `.gitattributes` keeps LF on new checkouts and commits.
- CPython's configure rejected the glibc multiarch triplet of the host GCC. A
  compiler wrapper in the build directory hides it.
- CPython's module table was regenerated during the build while `make` still
  used the earlier Makefile. The build now regenerates both first.
- BusyBox `login -f` refuses accounts whose password field starts with `!`.
  The `boughshift` account uses `x`, which matches no password hash.
- The group lookup in musl opens a Unix socket. The kernel lacked `CONFIG_NET`,
  so login could not set groups. The kernel now has `NET` and `UNIX`, and still
  no network driver.
- The build checks that Kconfig kept every requested kernel and BusyBox option.
- The VM runner finds Arch, Debian, and Ubuntu OVMF images, fails promptly when
  the guest check fails, and prints the end of the serial transcript on failure.

## Workspace engine

- A branch kept its original snapshot after Apply, so a second edit to an
  applied file was always a conflict. The catalog now records the applied
  version per branch, and Undo restores the previous one. Catalogs and journals
  without these entries still work.
- A process killed during Apply left a partial `.boughshift-*` copy in Main.
  Recovery now removes the copies that belong to its own transaction.
- A folder with a name above 100 characters can be registered.

## Verification

- `.github/workflows/checks.yml` runs on every push. Source commit
  `bccc3f6`, run
  [46524701240](https://github.com/opbsd/BoughshiftOS/actions/runs/46524701240),
  passed both jobs.
- 16 engine tests, including five new regression tests, and the four desktop
  checks on Qt's offscreen backend. Wayland was not rerun for this change.
- Image `boughshift-native-0.1.0-x86_64.iso`, SHA-256
  `c73261039a7c48ad8f88fe7e50f7c111b546d84ecdd8010068efc20cd88d7126`, built
  with GCC 13.3.0 on Ubuntu 24.04. The run keeps it as an artifact for 14 days.
- QEMU 8.2.2 booted it with Ubuntu's EDK II firmware, 512 MiB of RAM, and no
  disk or network adapter, with Secure Boot disabled. The guest ran Linux
  6.18.66-boughshift. As UID 1000 it passed Prepare, Apply, and Undo for Field
  Notes. The run does not record whether QEMU used KVM or TCG.

## Remaining work

- The native image is a serial console. It has no graphical runtime, packaging,
  installer, or physical hardware evidence.
- A conflict cannot be resolved within a branch. Copying Main's version into the
  branch clears it, and the next edit to that file conflicts again. Decide how
  the owner wants to resolve conflicts before changing this.
- The image is not reproducible yet. Commit `e226718`, with the same image
  inputs, passed the same checks in run 46525895409 with SHA-256
  `9fd621430df13828082f77f88682018a42797705111ffafe2cd30ef3ce279981`. Likely
  sources are initramfs file times and the random build paths; neither has been
  confirmed.
- The source has no declared license.
- `.directory` is a KDE folder setting committed with the initial upload.

Next, choose the source-built graphical runtime. Record its dependency set and
build order in `system/native/`, starting with shared musl and the Wayland
libraries, and keep the serial check passing at each step.
