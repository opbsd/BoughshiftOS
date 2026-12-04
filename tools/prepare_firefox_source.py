#!/usr/bin/env python3
"""Prepare an offline source build of Firefox for the x86-64 glibc ABI trial."""

import argparse
import os
from pathlib import Path
import re
import shutil
import subprocess
import tarfile
from tempfile import TemporaryDirectory

from abi_inputs import checksum, fetch, stage_packages, verify
from prepare_firefox import PROFILE, locked_inputs, stage_browser


SDK_LOCK = PROFILE.parent / "desktop-abi.lock"
TARGET_FILES = ("usr/include", "usr/lib/x86_64-linux-gnu", "lib/x86_64-linux-gnu",
                "usr/lib/pkgconfig", "usr/share/pkgconfig")


def build_inputs():
    source, host_tools, libraries = {}, {}, {}
    for line in (PROFILE / "source-build.lock").read_text().splitlines():
        if not line or line.startswith("#"):
            continue
        digest, url = line.split()
        name = url.rsplit("/", 1)[-1]
        if not re.fullmatch(r"[a-f0-9]{64}", digest) or not url.startswith("https://"):
            raise ValueError(f"Invalid source build input: {line}")
        if url.startswith("https://archive.mozilla.org/") and name.endswith(".source.tar.xz"):
            entries = source
        elif name.endswith(".pkg.tar.zst"):
            entries = host_tools
        elif url.startswith("https://deb.debian.org/") and name.endswith(".deb"):
            entries = libraries
        else:
            raise ValueError(f"Unexpected source build input: {line}")
        if name in entries:
            raise ValueError(f"Duplicate source build input: {name}")
        entries[name] = (digest, url)
    if len(source) != 1 or not host_tools or not libraries:
        raise ValueError("The source build needs a browser archive, host tools and target packages")

    _, runtime = locked_inputs()
    libraries.update({name: entry for name, entry in runtime.items()
                      if name.startswith(("fontconfig-config_", "fonts-dejavu-core_"))})
    sdk_line, = (line for line in SDK_LOCK.read_text().splitlines()
                 if line.startswith("x86-64--glibc-"))
    name, digest, url = sdk_line.split()
    return source, {name: (digest, url)}, host_tools, libraries


def unpack_locked(inputs, archives, destination, work, strip=0):
    destination.mkdir()
    for name, (digest, _) in archives.items():
        archive = work / name
        shutil.copyfile(inputs / name, archive)
        verify(archive, digest)
        subprocess.run(["tar", "-xf", str(archive), f"--strip-components={strip}",
                        "--no-same-owner", "--no-same-permissions", "-C", str(destination)],
                       check=True)
        archive.unlink()


def normalize_target_links(sysroot):
    # Debian development packages can link into /lib using absolute paths.
    # Outside a chroot the linker would resolve those paths on the host.
    for path in TARGET_FILES:
        for link in (sysroot / path).rglob("*"):
            if not link.is_symlink():
                continue
            target = link.readlink()
            if target.is_absolute():
                staged_target = (sysroot / target.relative_to("/")).resolve(strict=True)
                if not staged_target.is_relative_to(sysroot):
                    raise ValueError(f"Target development link escapes the sysroot: {link}")
                link.unlink()
                link.symlink_to(os.path.relpath(staged_target, link.parent))


def prepare(inputs, workspace, source, sdk, host_tools, libraries):
    if workspace.exists():
        raise FileExistsError(f"Source build workspace already exists: {workspace}")
    with TemporaryDirectory(prefix=".firefox-prepare-", dir=workspace.parent) as directory:
        work = Path(directory)
        staged = work / "staged"
        staged.mkdir()
        unpack_locked(inputs, source, staged / "source", work, strip=1)
        unpack_locked(inputs, sdk, staged / "bootlin", work, strip=1)
        unpack_locked(inputs, host_tools, staged / "host-tools", work)
        packages = stage_packages(inputs, libraries, work)
        sysroot = staged / "sysroot"
        (staged / "bootlin/x86_64-buildroot-linux-gnu/sysroot").rename(sysroot)
        for path in TARGET_FILES:
            package_tree = packages / path
            if not package_tree.exists():
                continue
            for entry in package_tree.rglob("*"):
                destination = sysroot / entry.relative_to(packages)
                if (entry.is_symlink() or entry.is_file()) and (destination.is_symlink() or destination.exists()):
                    raise ValueError(f"Package files overlap the SDK at {destination.relative_to(sysroot)}")
            shutil.copytree(package_tree, sysroot / path, symlinks=True, dirs_exist_ok=True)
        normalize_target_links(sysroot)
        packages.rename(staged / "packages")
        # Clang's host resource directory supplies headers. The locked WASI
        # compiler runtime supplies the wasm libraries under the same prefix.
        resource = staged / "host-tools/usr/lib/clang/23"
        (resource / "include").symlink_to("/usr/lib/clang/23/include")
        for name in ("obj", "state", "home"):
            (staged / name).mkdir()
        staged.rename(workspace)
    print(f"Prepared Firefox source trial in {workspace}")


def overlay(workspace, archive, base_abi, output):
    base_archive = base_abi / "runtime.tar"
    expected, name = (base_abi / "SHA256SUMS").read_text().split()
    if name != base_archive.name or not re.fullmatch(r"[a-f0-9]{64}", expected):
        raise ValueError("Expected the plain C/C++ ABI overlay checksum")
    if output.exists():
        raise FileExistsError(f"Firefox overlay destination already exists: {output}")
    with TemporaryDirectory(prefix=".firefox-overlay-", dir=output.parent) as directory:
        work = Path(directory)
        core = work / "core.tar"
        shutil.copyfile(base_archive, core)
        verify(core, expected)
        runtime = work / "runtime"
        runtime.mkdir()
        with tarfile.open(core) as contents:
            contents.extractall(runtime, filter="data")
        if any((runtime / name).exists() for name in ("opt", "etc")):
            raise ValueError("Use the plain C/C++ ABI overlay as the base")
        staged = work / "staged"
        staged.mkdir()
        browser = work / "browser.tar"
        shutil.copyfile(archive, browser)
        stage_browser(browser, (workspace / "sysroot").resolve(strict=True),
                      (workspace / "packages").resolve(strict=True), runtime, staged, "llvm-readelf")
        payload = staged / "runtime.tar"
        subprocess.run(["tar", "--sort=name", "--mtime=@1796342400", "--owner=0", "--group=0",
                        "--numeric-owner", "-cf", str(payload), "lib64", "usr", "etc", "opt"],
                       cwd=runtime, check=True)
        (staged / "SHA256SUMS").write_text(f"{checksum(payload)}  runtime.tar\n")
        (staged / "firefox-archive.sha256").write_text(f"{checksum(browser)}  {archive.name}\n")
        staged.rename(output)
    print(f"Staged the Firefox guest overlay in {output}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    acquire = commands.add_parser("fetch")
    acquire.add_argument("inputs", type=Path)
    stage = commands.add_parser("prepare")
    stage.add_argument("inputs", type=Path)
    stage.add_argument("workspace", type=Path)
    pack = commands.add_parser("overlay")
    for name in ("workspace", "archive", "base_abi", "output"):
        pack.add_argument(name, type=Path)
    args = parser.parse_args()
    if args.command == "overlay":
        overlay(args.workspace.resolve(strict=True), args.archive.resolve(strict=True),
                args.base_abi.resolve(strict=True), args.output.resolve())
    else:
        source, sdk, host_tools, libraries = build_inputs()
        if args.command == "fetch":
            fetch(args.inputs, source, timeout=600)
            fetch(args.inputs, sdk | host_tools | libraries)
        else:
            prepare(args.inputs.resolve(strict=True), args.workspace.resolve(), source,
                    sdk, host_tools, libraries)


if __name__ == "__main__":
    main()
