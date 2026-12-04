#!/usr/bin/env python3
"""Boot the RootWeave native preview in an offline UEFI VM."""

import argparse
import gzip
import os
from pathlib import Path
import selectors
import shlex
import shutil
import subprocess
import sys
import tarfile
from tempfile import TemporaryDirectory
import time


# Firmware locations: Arch and Debian or Ubuntu.
FIRMWARE_NAMES = (
    ("OVMF_CODE.4m.fd", "OVMF_VARS.4m.fd"),
    ("OVMF_CODE_4M.fd", "OVMF_VARS_4M.fd"),
)
FIRMWARE_DIRECTORIES = (Path("/usr/share/edk2/x64"), Path("/usr/share/OVMF"))

CHECK_OK = b"\nROOTWEAVE_NATIVE_CHECK_OK\r\n"
CHECK_FAILED = b"\nROOTWEAVE_NATIVE_CHECK_FAILED\r\n"
CHECK_COMMAND = (
    'test "$(id -u)" -eq 1000 && '
    'test "$(id -un)" = rootweave && '
    'test -d /sys/firmware/efi && '
    'test "$HOME" = /home/rootweave && '
    'test "$(hostname)" = rootweave && '
    '. /etc/os-release && '
    'test "$ID" = rootweave && '
    'test "$PRETTY_NAME" = "RootWeave Native Preview" && '
    'test ! -e /etc/arch-release && '
    'test ! -e /usr/bin/pacman && '
    'uname -r && '
    'rootweave-demo'
)

ABI_FILE_CHECK = (
    "from hashlib import sha256; from pathlib import Path; "
    "manifest = Path('/usr/share/rootweave/desktop-abi/files.sha256'); "
    "entries = [line.split() for line in manifest.read_text().splitlines()]; "
    "assert len(entries) == 7; "
    "assert all(sha256(Path('/', path).read_bytes()).hexdigest() == digest "
    "for digest, path in entries); print('ABI payload hashes OK')"
)
ABI_CHECK = (
    f"python3 -c {shlex.quote(ABI_FILE_CHECK)} && "
    "/lib64/ld-linux-x86-64.so.2 --list /usr/bin/desktop-abi-c && "
    "/lib64/ld-linux-x86-64.so.2 --list /usr/bin/desktop-abi-cxx && "
    "/usr/bin/desktop-abi-c && /usr/bin/desktop-abi-cxx"
)
QT_WAYLAND_CHECK = "python3 /usr/share/rootweave/qt-wayland/check.py"
FIREFOX_CHECK = "python3 /usr/share/rootweave/firefox/check.py"


def read_until(process, transcript, marker, timeout, failure=None):
    deadline = time.monotonic() + timeout
    with selectors.DefaultSelector() as selector:
        selector.register(process.stdout, selectors.EVENT_READ)
        while marker not in transcript:
            if failure and failure in transcript:
                raise RuntimeError("The guest check failed. See the serial transcript.")
            remaining = deadline - time.monotonic()
            if remaining <= 0 or not selector.select(remaining):
                raise RuntimeError(f"Timed out waiting for {marker.decode().strip()}.")
            chunk = os.read(process.stdout.fileno(), 65536)
            if not chunk:
                raise RuntimeError("QEMU stopped before completing the native check.")
            transcript.extend(chunk)


def run_check(command, path, timeout, guest_checks=CHECK_COMMAND):
    transcript = bytearray()
    process = subprocess.Popen(
        command, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
    )
    try:
        read_until(process, transcript, b"rootweave$ ", timeout)
        check = (
            f'{{ {guest_checks}; }} && '
            'printf "\\nROOTWEAVE_NATIVE_CHECK_OK\\n" || '
            'printf "\\nROOTWEAVE_NATIVE_CHECK_FAILED\\n"\n'
        )
        process.stdin.write(check.encode())
        process.stdin.flush()
        read_until(process, transcript, CHECK_OK, timeout, CHECK_FAILED)
    except RuntimeError:
        sys.stderr.buffer.write(transcript[-8192:] + b"\n")
        raise
    finally:
        if process.poll() is None:
            process.terminate()
            try:
                process.wait(timeout=5)
            except subprocess.TimeoutExpired:
                process.kill()
                process.wait()
        if path:
            path.write_bytes(transcript)
    print("Native UEFI, regular user and Field Notes checks passed.")


def desktop_abi_boot(image, evidence, work):
    subprocess.run(["sha256sum", "--check", "SHA256SUMS"], cwd=evidence, check=True)
    efi_image = work / "efi.img"
    kernel = work / "BOOTX64.EFI"
    subprocess.run(
        ["xorriso", "-osirrox", "on", "-indev", str(image), "-extract", "/efi.img", str(efi_image)],
        check=True,
    )
    subprocess.run(["mcopy", "-i", str(efi_image), "::/EFI/BOOT/BOOTX64.EFI", str(kernel)], check=True)
    runtime = work / "runtime"
    runtime.mkdir()
    with tarfile.open(evidence / "runtime.tar") as archive:
        archive.extractall(runtime, filter="data")
    filenames = sorted(os.fsencode(path.relative_to(runtime)) for path in runtime.rglob("*"))
    overlay = work / "desktop-abi.cpio"
    with overlay.open("wb") as stream:
        subprocess.run(
            ["cpio", "--null", "--create", "--format=newc", "--owner=0:0", "--reproducible", "--quiet"],
            cwd=runtime, input=b"\0".join(filenames) + b"\0", stdout=stream, check=True,
        )
    compressed = overlay.with_suffix(".cpio.gz")
    with overlay.open("rb") as source, compressed.open("wb") as dest:
        with gzip.GzipFile(fileobj=dest, mode="wb", compresslevel=1, mtime=0) as archive:
            shutil.copyfileobj(source, archive)
    return ["-kernel", str(kernel), "-initrd", str(compressed)]


def find_firmware(directory):
    for folder in (directory,) if directory else FIRMWARE_DIRECTORIES:
        for names in FIRMWARE_NAMES:
            code, variables = (folder / name for name in names)
            if code.is_file() and variables.is_file():
                return code, variables
    return None


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("image", type=Path)
    parser.add_argument("--check", action="store_true", help="Run the guest verification and exit.")
    parser.add_argument("--log", type=Path, help="Save the guest serial transcript in check mode.")
    parser.add_argument("--desktop-abi", type=Path, metavar="EVIDENCE",
                        help="Also boot and exercise the dynamic runtime from the ABI trial.")
    parser.add_argument("--qt-wayland", action="store_true",
                        help="Also run the headless Weston and Qt check in the ABI overlay.")
    parser.add_argument("--pyside6", action="store_true",
                        help="Also verify dynamic CPython and PySide6 with headless Weston.")
    parser.add_argument("--firefox", action="store_true",
                        help="Also verify that upstream Firefox renders a local page headlessly.")
    parser.add_argument("--tcg", action="store_true", help="Use QEMU software emulation.")
    parser.add_argument("--ovmf-directory", type=Path,
                        help="Folder with the 4 MiB OVMF code and variable images.")
    args = parser.parse_args()
    image = args.image.resolve(strict=True)
    firmware = find_firmware(args.ovmf_directory)
    if firmware is None:
        parser.error("No 4 MiB OVMF firmware found. Pass its folder with --ovmf-directory.")
    code, stored_variables = firmware
    if (args.log or args.desktop_abi) and not args.check:
        parser.error("--log and --desktop-abi require --check.")
    if (args.qt_wayland or args.pyside6 or args.firefox) and not args.desktop_abi:
        parser.error("--qt-wayland, --pyside6 and --firefox require --desktop-abi.")
    if args.firefox and (args.qt_wayland or args.pyside6):
        parser.error("--firefox uses a separate overlay from the Qt and PySide6 checks.")

    kvm = not args.tcg and os.access("/dev/kvm", os.R_OK | os.W_OK)
    accelerator, cpu = ("kvm", "host") if kvm else ("tcg", "max")
    # The larger overlay needs room for both the initrd and its unpacked files.
    memory = 512
    if args.pyside6:
        memory = 1024
    if args.firefox:
        memory = 2048
    with TemporaryDirectory(prefix="rootweave-vm-") as directory:
        work = Path(directory)
        variables = work / "OVMF_VARS.fd"
        shutil.copyfile(stored_variables, variables)
        command = [
            "qemu-system-x86_64", "-name", "RootWeave Native Preview",
            "-machine", f"q35,accel={accelerator}", "-cpu", cpu, "-m", str(memory), "-smp", "2",
            "-drive", f"if=pflash,format=raw,readonly=on,file={code}",
            "-drive", f"if=pflash,format=raw,file={variables}",
            "-cdrom", str(image), "-boot", "order=d", "-nic", "none", "-display", "none",
        ]
        if args.check:
            guest_checks = CHECK_COMMAND
            if args.desktop_abi:
                # Direct EFI-stub boot accepts a separate initramfs. Regular checks boot the ISO.
                command += desktop_abi_boot(image, args.desktop_abi, work)
                guest_checks += " && " + ABI_CHECK
            if args.qt_wayland or args.pyside6:
                guest_checks += " && " + QT_WAYLAND_CHECK
            if args.pyside6:
                guest_checks += " && " + QT_WAYLAND_CHECK + " --pyside6"
            if args.firefox:
                guest_checks += " && " + FIREFOX_CHECK
            run_check(command + ["-monitor", "none", "-serial", "stdio"],
                      args.log, 60 if kvm and not args.firefox else 240, guest_checks)
            if args.desktop_abi:
                print("Dynamic C and C++ ABI probes passed in the guest.")
            if args.qt_wayland or args.pyside6:
                print("Qt loaded its Wayland plugin and Weston mapped the guest surface.")
            if args.pyside6:
                print("Dynamic CPython imported PySide6 and Weston mapped its raster surface.")
            if args.firefox:
                print("Upstream Firefox rendered a local page headlessly in the guest.")
            return 0
        return subprocess.call(command + ["-serial", "mon:stdio"])


if __name__ == "__main__":
    raise SystemExit(main())
