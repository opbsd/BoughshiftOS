#!/usr/bin/env python3
"""Stage the locked upstream Firefox fixture for the native ABI experiment."""

import argparse
from pathlib import Path
import re
import shutil
import subprocess
from tempfile import TemporaryDirectory

from abi_inputs import fetch, install, loader_dependencies, stage_packages, verify


PROFILE = Path(__file__).resolve().parents[1] / "system/native/firefox"
INTERPRETER = "/lib64/ld-linux-x86-64.so.2"
MULTIARCH = "usr/lib/x86_64-linux-gnu"
FIREFOX_URL = re.compile(
    r"https://archive\.mozilla\.org/pub/firefox/releases/(?P<version>[0-9.]+esr)"
    r"/linux-x86_64/en-US/firefox-(?P=version)\.tar\.xz"
)
PACKAGE_URL = re.compile(r"https://deb\.debian\.org/debian(?:-security)?/pool/[\w.+~/%-]+\.deb")


def locked_inputs():
    browser = {}
    packages = {}
    for line in (PROFILE / "inputs.lock").read_text().splitlines():
        if not line or line.startswith("#"):
            continue
        digest, url = line.split()
        name = url.rsplit("/", 1)[-1]
        if not re.fullmatch(r"[a-f0-9]{64}", digest):
            raise ValueError(f"Invalid Firefox ABI lock entry: {line}")
        if FIREFOX_URL.fullmatch(url) and not browser:
            browser[name] = (digest, url)
        elif PACKAGE_URL.fullmatch(url) and name not in packages:
            packages[name] = (digest, url)
        else:
            raise ValueError(f"Invalid Firefox ABI lock entry: {line}")
    if not browser or not packages:
        raise ValueError("The Firefox ABI lock needs one browser archive and its Debian libraries")
    return browser, packages


def stage_libraries(sysroot, packages, runtime, browser, evidence):
    images = (browser / "firefox", browser / "libxul.so")
    staged = (runtime / "lib64", runtime / "usr/lib64", browser)
    search = (*staged, sysroot / "lib", sysroot / "usr/lib",
              packages / MULTIARCH, packages / "lib/x86_64-linux-gnu")
    loader = runtime / INTERPRETER.lstrip("/")
    report = evidence / "firefox-loader.txt"
    for image, path in loader_dependencies(loader, search, images, report):
        resolved = path.resolve(strict=True)
        if resolved.is_relative_to(runtime):
            continue
        if resolved.is_relative_to(sysroot):
            dest = runtime / "lib64" / path.name
        elif resolved.is_relative_to(packages):
            dest = runtime / "usr/lib64" / path.name
        else:
            raise RuntimeError(f"Unexpected library for {image.name}: {path}")
        install(path, dest)
    for image, path in loader_dependencies(loader, staged, images, evidence / "firefox-staged-loader.txt"):
        if not path.resolve(strict=True).is_relative_to(runtime):
            raise RuntimeError(f"Unstaged library for {image.name}: {path}")


def stage_browser(archive_path, sysroot, stage, runtime, evidence, readelf):
    (runtime / "opt").mkdir()
    subprocess.run(
        ["tar", "--extract", "--file", str(archive_path), "--no-same-owner", "--no-same-permissions"],
        cwd=runtime / "opt", check=True,
    )
    browser = runtime / "opt/firefox"
    elf = subprocess.check_output(
        [readelf, "-hlWdV", "firefox", "libxul.so", "libmozgtk.so", "libmozsandbox.so"],
        cwd=browser, text=True,
    )
    (evidence / "firefox-elf.txt").write_text(elf)
    if not re.search(r"Machine:.*X86-64", elf) or f"Requesting program interpreter: {INTERPRETER}]" not in elf:
        raise ValueError("Expected the x86-64 glibc interpreter in Firefox")
    stage_libraries(sysroot, stage, runtime, browser, evidence)
    for path in ("etc/fonts/fonts.conf", "usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"):
        install(stage / path, runtime / path)
    guest = runtime / "usr/share/rootweave/firefox"
    install(PROFILE / "guest_check.py", guest / "check.py")


def build(inputs, browser_input, packages, sysroot, runtime, evidence, readelf):
    with TemporaryDirectory(prefix="firefox-abi-") as directory:
        work = Path(directory)
        (name, (digest, _)), = browser_input.items()
        archive_path = work / name
        shutil.copyfile(inputs / name, archive_path)
        verify(archive_path, digest)
        stage = stage_packages(inputs, packages, work)
        stage_browser(archive_path, sysroot, stage, runtime, evidence, readelf)

    (evidence / "firefox-inputs.sha256").write_text(
        "".join(f"{digest}  {name}\n" for name, (digest, _) in (browser_input | packages).items())
    )
    print("Firefox and GTK runtime staged")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    acquire = commands.add_parser("fetch")
    acquire.add_argument("inputs", type=Path)
    prepare = commands.add_parser("build")
    for path in ("inputs", "sysroot", "runtime", "evidence"):
        prepare.add_argument(path, type=lambda value: Path(value).resolve(strict=True))
    prepare.add_argument("readelf", type=Path)
    args = parser.parse_args()
    browser, packages = locked_inputs()
    if args.command == "fetch":
        fetch(args.inputs, browser | packages)
    else:
        build(args.inputs, browser, packages, args.sysroot, args.runtime, args.evidence, args.readelf.absolute())


if __name__ == "__main__":
    main()
