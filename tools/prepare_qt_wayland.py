#!/usr/bin/env python3
"""Stage the locked Qt and Weston fixtures for the native ABI experiment."""

import argparse
from hashlib import file_digest
from pathlib import Path
import re
import shutil
import subprocess
from tempfile import TemporaryDirectory
from urllib.parse import urlsplit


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


def checksum(path):
    with path.open("rb") as stream:
        return file_digest(stream, "sha256").hexdigest()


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


def verify(path, digest):
    if checksum(path) != digest:
        raise ValueError(f"Checksum mismatch: {path.name}")


def fetch(inputs, packages):
    inputs.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(prefix=".qt-wayland-", dir=inputs) as directory:
        for name, (digest, url) in packages.items():
            dest = inputs / name
            if not dest.exists():
                download = Path(directory) / name
                subprocess.run(
                    ["curl", "--fail", "--silent", "--show-error", "--location", "--retry", "3",
                     "--connect-timeout", "15", "--max-time", "120",
                     "--proto", "=https", "--proto-redir", "=https",
                     "--output", str(download), url], check=True,
                )
                verify(download, digest)
                download.replace(dest)
            verify(dest, digest)
    print(f"Verified {len(packages)} Qt and Weston packages")


def install(source, dest):
    dest.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(source, dest)
    dest.chmod(0o755 if source.stat().st_mode & 0o111 else 0o644)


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
    with (evidence / "wayland-loader.txt").open("w") as report:
        for image in (binary, *(stage / path for path in COMPONENTS)):
            listings = subprocess.check_output(
                [str(loader), "--inhibit-cache", "--library-path", ":".join(map(str, search)),
                 "--list", str(image)], text=True,
            )
            print(image.name, listings, sep="\n", file=report)
            for line in listings.splitlines():
                if " => " not in line:
                    continue
                path = Path(line.split(" => ", 1)[1].split(" (", 1)[0])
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


def build(inputs, packages, sysroot, cxx, runtime, evidence):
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
    (evidence / "wayland-inputs.sha256").write_text(
        "".join(f"{digest}  {name}\n" for name, (digest, _) in packages.items())
    )
    print("Qt and Weston runtime staged")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("fetch").add_argument("inputs", type=Path)
    prepare = commands.add_parser("build")
    for path in ("inputs", "sysroot", "runtime", "evidence"):
        prepare.add_argument(path, type=lambda value: Path(value).resolve(strict=True))
    # The Bootlin compiler wrapper uses the invoked filename to select the tool.
    prepare.add_argument("cxx", type=Path)
    args = parser.parse_args()
    packages = locked_packages()
    if args.command == "fetch":
        fetch(args.inputs, packages)
    else:
        build(args.inputs, packages, args.sysroot, args.cxx.absolute(), args.runtime, args.evidence)


if __name__ == "__main__":
    main()
