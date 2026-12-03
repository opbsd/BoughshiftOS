#!/usr/bin/env python3
"""Stage the locked Qt and Weston fixtures for the native ABI experiment."""

import argparse
from pathlib import Path
import re
import shutil
import subprocess
from tempfile import TemporaryDirectory
from urllib.parse import urlsplit

from abi_inputs import checksum, fetch, install, loader_dependencies, verify
import pyside6_abi


PROFILE = Path(__file__).resolve().parents[1] / "system/native/qt-wayland"
MULTIARCH = Path("usr/lib/x86_64-linux-gnu")
QT_PLUGINS = MULTIARCH / "qt6/plugins"
WESTON_LIBS = MULTIARCH / "weston"
COMPONENTS = (
    Path("usr/bin/weston"),
    MULTIARCH / "libweston-10/headless-backend.so",
    WESTON_LIBS / "kiosk-shell.so",
    QT_PLUGINS / "platforms/libqwayland-generic.so",
    QT_PLUGINS / "wayland-shell-integration/libxdg-shell.so",
)
FONT = Path("usr/share/fonts/truetype/dejavu/DejaVuSans.ttf")
FONT_CONFIG = Path("etc/fonts/fonts.conf")
XKB = Path("usr/share/X11/xkb")
GUEST_CHECK = Path("usr/share/rootweave/qt-wayland/check.py")


def locked_packages():
    packages = {}
    for line in (PROFILE / "packages.lock").read_text().splitlines():
        if not line or line.startswith("#"):
            continue
        digest, url = line.split()
        origin = urlsplit(url)
        name = Path(origin.path).name
        if (not re.fullmatch(r"[a-f0-9]{64}", digest) or origin.scheme != "https"
                or origin.netloc != "deb.debian.org" or not name.endswith(".deb")
                or name in packages):
            raise ValueError(f"Invalid Wayland lock entry: {line}")
        packages[name] = (digest, url)
    if not packages:
        raise ValueError("The Wayland dependency lock is empty")
    return packages


def stage_packages(inputs, packages, work):
    stage = work / "packages"
    stage.mkdir()
    # Check private copies before extracting any package.
    for name, (digest, _) in packages.items():
        dest = work / name
        shutil.copyfile(inputs / name, dest)
        verify(dest, digest)
    for name in packages:
        subprocess.run(["dpkg-deb", "--extract", str(work / name), str(stage)], check=True)
    return stage


def build_probe(cxx, sysroot, stage, runtime, work, evidence):
    lib = stage / MULTIARCH
    binary = runtime / "usr/bin/qt-wayland-probe"
    # Compile a relative source path and normalize any embedded header paths.
    shutil.copyfile(PROFILE / "probe.cpp", work / "probe.cpp")
    with (evidence / "wayland-link.txt").open("w") as trace:
        subprocess.run(
            [cxx, f"--sysroot={sysroot}", "-std=c++17", "-fPIC", "-Wall", "-Wextra", "-Werror",
             f"-ffile-prefix-map={work}=/build/rootweave-qt-wayland",
             f"-ffile-prefix-map={sysroot.parent}=/build/rootweave-desktop-abi",
             f"-I{stage}/usr/include/x86_64-linux-gnu/qt6", f"-L{lib}",
             f"-Wl,-rpath-link,{lib}", f"-Wl,-rpath-link,{stage}/lib/x86_64-linux-gnu",
             "-Wl,-t", "-o", str(binary), "probe.cpp", "-lQt6Gui", "-lQt6Core"],
            cwd=work, stdout=trace, check=True,
        )
    return binary


def stage_libraries(sysroot, stage, runtime, binary, evidence):
    loader = sysroot / "lib64/ld-linux-x86-64.so.2"
    search = (sysroot / "lib", sysroot / "usr/lib", stage / MULTIARCH,
              stage / WESTON_LIBS, stage / "lib/x86_64-linux-gnu")
    images = (binary, *(stage / path for path in COMPONENTS))
    for image, path in loader_dependencies(loader, search, images, evidence / "wayland-loader.txt"):
        resolved = path.resolve(strict=True)
        if resolved.is_relative_to(sysroot):
            # The serial ABI overlay already stages the core C/C++ runtimes.
            candidates = (runtime / "lib64" / path.name, runtime / "usr/lib64" / path.name)
            dest = next((item for item in candidates if item.exists()), candidates[0])
        elif resolved.is_relative_to(stage):
            relpath = path.relative_to(stage)
            dest = runtime / (relpath if relpath.parent == WESTON_LIBS
                              else Path("usr/lib64") / path.name)
        else:
            raise RuntimeError(f"Unexpected library for {image.name}: {path}")
        if dest.exists():
            verify(dest, checksum(path))
        else:
            install(path, dest)


def build(inputs, packages, sysroot, cxx, runtime, evidence, with_pyside6):
    with TemporaryDirectory(prefix="qt-wayland-") as directory:
        work = Path(directory)
        stage = stage_packages(inputs, packages, work)
        for file in (*COMPONENTS, FONT, FONT_CONFIG):
            install(stage / file, runtime / file)
        shutil.copytree(stage / XKB, runtime / XKB)
        install(PROFILE / "guest_check.py", runtime / GUEST_CHECK)
        binary = build_probe(cxx, sysroot, stage, runtime, work, evidence)
        stage_libraries(sysroot, stage, runtime, binary, evidence)
        readelf = str(cxx).removesuffix("g++") + "readelf"
        with (evidence / "wayland-elf.txt").open("w") as report:
            subprocess.run(
                [readelf, "-hlWdV", str(binary), *(str(runtime / file) for file in COMPONENTS)],
                stdout=report, check=True,
            )
        if with_pyside6:
            pyside6_abi.build(inputs, sysroot, cxx, runtime, evidence, stage / MULTIARCH)
    (evidence / "wayland-inputs.sha256").write_text(
        "".join(f"{digest}  {name}\n" for name, (digest, _) in packages.items())
    )
    print("Qt and Weston runtime staged")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    acquire = commands.add_parser("fetch")
    acquire.add_argument("inputs", type=Path)
    acquire.add_argument("--pyside6", action="store_true")
    prepare = commands.add_parser("build")
    for path in ("inputs", "sysroot", "runtime", "evidence"):
        prepare.add_argument(path, type=lambda value: Path(value).resolve(strict=True))
    # The Bootlin compiler wrapper uses the invoked filename to select the tool.
    prepare.add_argument("cxx", type=Path)
    prepare.add_argument("--pyside6", action="store_true")
    args = parser.parse_args()
    packages = locked_packages()
    if args.command == "fetch":
        fetch(args.inputs, packages)
        if args.pyside6:
            fetch(args.inputs, pyside6_abi.locked_inputs())
    else:
        build(args.inputs, packages, args.sysroot, args.cxx.absolute(), args.runtime, args.evidence, args.pyside6)


if __name__ == "__main__":
    main()
