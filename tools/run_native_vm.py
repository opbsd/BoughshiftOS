#!/usr/bin/env python3
"""Boot the RootWeave native preview in an offline UEFI VM."""

import argparse
import os
from pathlib import Path
import selectors
import shutil
import subprocess
import sys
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
    '{ test "$(id -u)" -eq 1000 && '
    'test "$(id -un)" = rootweave && '
    'test -d /sys/firmware/efi && '
    'test "$HOME" = /home/rootweave && '
    'test "$(hostname)" = rootweave && '
    'grep -qx "ID=rootweave" /etc/os-release && '
    'grep -qx \'PRETTY_NAME="RootWeave Native Preview"\' /etc/os-release && '
    'test ! -e /etc/arch-release && '
    'test ! -e /usr/bin/pacman && '
    'uname -r && '
    'rootweave-demo; } && '
    'printf "\\nROOTWEAVE_NATIVE_CHECK_OK\\n" || '
    'printf "\\nROOTWEAVE_NATIVE_CHECK_FAILED\\n"\n'
)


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


def run_check(command, path, timeout):
    transcript = bytearray()
    process = subprocess.Popen(
        command, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
    )
    try:
        read_until(process, transcript, b"rootweave$ ", timeout)
        process.stdin.write(CHECK_COMMAND.encode())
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
    parser.add_argument("--ovmf-directory", type=Path,
                        help="Folder with the 4 MiB OVMF code and variable images.")
    args = parser.parse_args()
    image = args.image.resolve(strict=True)
    firmware = find_firmware(args.ovmf_directory)
    if firmware is None:
        parser.error("No 4 MiB OVMF firmware found. Pass its folder with --ovmf-directory.")
    code, stored_variables = firmware
    if args.log and not args.check:
        parser.error("--log requires --check.")

    kvm = os.access("/dev/kvm", os.R_OK | os.W_OK)
    accelerator, cpu = ("kvm", "host") if kvm else ("tcg", "max")
    with TemporaryDirectory(prefix="rootweave-vm-") as directory:
        variables = Path(directory) / "OVMF_VARS.fd"
        shutil.copyfile(stored_variables, variables)
        command = [
            "qemu-system-x86_64", "-name", "RootWeave Native Preview",
            "-machine", f"q35,accel={accelerator}", "-cpu", cpu, "-m", "512", "-smp", "2",
            "-drive", f"if=pflash,format=raw,readonly=on,file={code}",
            "-drive", f"if=pflash,format=raw,file={variables}",
            "-cdrom", str(image), "-boot", "order=d", "-nic", "none", "-display", "none",
        ]
        if args.check:
            run_check(command + ["-monitor", "none", "-serial", "stdio"], args.log, 60 if kvm else 240)
            return 0
        return subprocess.call(command + ["-serial", "mon:stdio"])


if __name__ == "__main__":
    raise SystemExit(main())
