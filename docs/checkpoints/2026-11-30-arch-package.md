# 2026-11-30 · Arch package and desktop launcher

[Previous checkpoint](2026-11-30-native-desktop.md) · [Roadmap](../../ROADMAP.md)

## Package milestone

Boughshift `0.1.0-1` builds through `makepkg` from a committed source snapshot. The recipe checks version agreement with the Python project and launcher. The package installs `/usr/bin/boughshift` and the `io.github.opbsd.BoughshiftOS.desktop` menu entry. Qt uses the same desktop ID on Wayland. [Arch build and install instructions](../../packaging/arch/README.md)

- Source commit `84dc74cad521cad099ba397617412828ff128f9f`.
- Source archive SHA-256 `5274283aed401dc4d52eb3f76cc4745f696680b3422be71276bf9748a1edbd13`.
- Local artifact `dist/arch/boughshift-0.1.0-1-any.pkg.tar.zst`.
- Package SHA-256 `d9cfde3de24c7cc409842919c1989eeb21b0cbc12bd5c17d4162903b097317c6`.

## Verification

- `makepkg` verified the source archive, built the Python wheel, passed all 11 workspace tests, and validated the desktop entry.
- Installed with `pacman -U` inside a temporary root in a user namespace. The temporary package database was seeded with metadata for the four Arch dependencies already installed on the development machine. `pacman -Qkk boughshift` reported 35 files and zero altered files. The installed launcher reported Boughshift 0.1.0. The host package database was outside the test root.
- The four desktop checks passed against the installed Python modules. On KDE/Wayland, GIO launched the installed desktop entry with a temporary data directory. Qt keyboard and mouse events drove the Field Notes workflow in that launched process. The trial combined the newer Main headline and route with the selected branch CSS. Apply changed only `style.css`, leaving out the unchecked palette note and generated output. Undo restored the original CSS, and **Open Trial** opened the trial directory in Dolphin.
- An AT-SPI probe found the app and its file cells. The stylesheet cell exposed a Toggle action, but invoking it through AT-SPI did not check the file. The keyboard and mouse checks passed. The AT-SPI behavior remains open for a separate accessibility check.
- QEMU started a paused x86-64 machine with KVM. EDK II UEFI firmware is present. This check establishes that KVM is available for the next milestone.

## Remaining work

The package is a local build. The source has no declared release license yet, and `namcap` reports that gap. The Archiso profile, bootable image, and installer are pending.

Prepare `system/archiso/` in a disposable Arch build guest. Add the Boughshift package, a regular live user, and a minimal Plasma Wayland session. Build the x86-64 UEFI image, record its SHA-256 and package manifest, then boot it in QEMU and repeat the Field Notes workflow with the network disconnected.
