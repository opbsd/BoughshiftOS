# 2026-12-03 · Headless Qt and Wayland

[Previous engineering checkpoint](2026-12-03-desktop-abi-probes.md) ·
[Phase 01](../phases/01-independent-core.md) · [ADR-002](../decisions/0002-libc.md) ·
[Verification procedure](../TESTING.md#headless-qt-and-wayland-trial)

## Revision and fixture

The trial started at `main` revision
`06a6f73038727747b96919e27552de2a31eda269` (tree
`5958e76360bd6c908774239504c8a80b7d4bf50c`). The tested Git blobs were
`42408f741a07ac6fa3022500ab3f0b47bdce7202` for
`tools/check_desktop_abi.sh`, `d6df60ffd5f16dbe014b4f9f33850d9bab4a1cc7`
for `tools/prepare_qt_wayland.py`, and
`7d80e4a4f3149364eda054918a7eb9f6e14cf760` for the VM runner. The three
fixture files in `system/native/qt-wayland/` have blobs
`afeebc8ed38d9c8772274e21fb60717ac4b12934` for the lock,
`3db5178e020e8f3ada44d355c02ddbaf9481e532` for the C++ probe and
`aec6db9050f036a37b44395a18555bfd1ce7286c` for the guest check.

The [Qt 6.4.2 Wayland plugin](https://packages.debian.org/bookworm/qt6-wayland),
[Weston 10.0.1](https://packages.debian.org/bookworm/weston), and their
supporting packages are Debian Bookworm binary fixtures for the trial. APT
validated the signed Bookworm and Bookworm Security metadata with the Debian
archive keyring. The 57 package digests in the lock match the authenticated
indexes. The signed `InRelease` SHA-256 digests were
`77737fa4b34f2693e982cc9ee35736816c35a7778fc2d326cc1bbf5b301fe1aa`
for Bookworm and
`024f023cb2aafd6ed4dd2d93b1db40e527112f4f2ff6bb01ab6c7b0922329e53`
for Bookworm Security. A fresh fetch from the locked URLs verified every
package. The offline build extracts private checked copies with
`dpkg-deb` and uses the Bootlin glibc and GCC runtime from the first ABI
trial. Weston and Qt enter the disposable overlay through the optional
test path. The current native ISO remains the serial preview.

## Build and guest evidence

Two clean builds in the digest-pinned Bookworm environment used different
work path lengths and produced identical bytes. Local builds used
Bubblewrap without network access. The regular C/C++ ABI build also
reproduced the exact previous archive with the Qt option omitted.

```text
094b8cbde29f9deb995a4b36bc55b5cce13df6f6c0318a635067477fd31f948e  qt-wayland-probe
9a449e3a9686bc4aa2927be6c83fb76cc6da7c3e80ffeac71c839eb496ef35a7  runtime.tar
```

The overlay tar is 79,994,880 bytes. The probe uses
`/lib64/ld-linux-x86-64.so.2`, directly needs `libQt6Gui.so.6` and
`libQt6Core.so.6` alongside the C and C++ runtime, and uses symbols up to
`GLIBC_2.34`, `GLIBCXX_3.4.30`, `CXXABI_1.3.9` and `Qt_6.4` in the
respective families. The guest loader resolves the Qt libraries in
`/usr/lib64`. Qt loads the generic Wayland platform plugin and the XDG
shell integration in their Qt plugin directories. Weston resolves its
headless backend and kiosk shell through the staged module paths.

The [verified preview ISO](2026-12-03-desktop-abi-probes.md#offline-guest-evidence)
booted through OVMF under QEMU TCG with no guest disk or network adapter.
Weston used Pixman and created its socket as UID 1000. The Qt client
received `xdg_surface.configure`, attached a `wl_shm` buffer and committed
it. Weston returned `wl_surface.enter` for that same surface. The C and C++
probes, Field Notes Prepare/Apply/Undo, 27 engine tests and four offscreen
desktop tests passed.

The first staging attempt missed Weston's private `libexec_weston.so.0`
during host-side dependency inspection. It now retains that library at
Weston's compiled search path. The first guest run also reported a missing
Fontconfig configuration. The final overlay includes the locked config
and DejaVu Sans. In the negative guest test, removing the XDG integration
left the client able to exit successfully with the Wayland platform
loaded. The protocol check rejected that run because the client had no
configured XDG surface.

## Next step

P01-T06 remains **IN_PROGRESS**. Lock a matching glibc CPython, PySide6 and
Qt runtime, then run `python3 -c 'import PySide6.QtGui'` inside the guest.
Inspect the Python extension dependencies and apply the same protocol
check to a PySide6 raster window. Hardware acceleration, real keyboard and
mouse input, an installed desktop session and the application matrix
remain open.
