"""Checksum and staging helpers for the offline desktop ABI trials."""

from hashlib import file_digest
from pathlib import Path
import shutil
import subprocess
from tempfile import TemporaryDirectory


def checksum(path):
    with path.open("rb") as stream:
        return file_digest(stream, "sha256").hexdigest()


def verify(path, digest):
    if checksum(path) != digest:
        raise ValueError(f"Checksum mismatch: {path.name}")


def fetch(inputs, packages, *, timeout=120):
    inputs.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(prefix=".abi-input-", dir=inputs) as directory:
        for name, (digest, url) in packages.items():
            dest = inputs / name
            if not dest.exists():
                download = Path(directory) / name
                subprocess.run(
                    ["curl", "--fail", "--silent", "--show-error", "--location", "--retry", "3",
                     "--connect-timeout", "15", "--max-time", str(timeout),
                     "--proto", "=https", "--proto-redir", "=https",
                     "--output", str(download), url], check=True,
                )
                verify(download, digest)
                download.replace(dest)
            verify(dest, digest)
    print(f"Verified {len(packages)} locked ABI inputs")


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


def install(source, dest):
    dest.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(source, dest)
    dest.chmod(0o755 if source.stat().st_mode & 0o111 else 0o644)


def loader_dependencies(loader, search, images, report_path):
    with report_path.open("w") as report:
        for image in images:
            listing = subprocess.check_output(
                [str(loader), "--inhibit-cache", "--library-path", ":".join(map(str, search)),
                 "--list", str(image)], text=True,
            )
            print(image.name, listing, sep="\n", file=report)
            for line in listing.splitlines():
                if " => " in line:
                    yield image, Path(line.split(" => ", 1)[1].split(" (", 1)[0])
