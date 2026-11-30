#!/usr/bin/env python3
"""Boot the Boughshift native preview in an offline UEFI VM."""

import argparse
import os
from pathlib import Path
import selectors
import shutil
import subprocess
from tempfile import TemporaryDirectory
import time


CHECK_COMMAND = (
    'test "$(id -u)" -eq 1000 && '
    'test -d /sys/firmware/efi && '
    'test "$HOME" = /home/boughshift && '
    'test ! -e /etc/arch-release && '
    'test ! -e /usr/bin/pacman && '
    'uname -r && '
    'boughshift-demo && '
    'printf "\\nBOUGHSHIFT_NATIVE_CHECK_OK\\n"\n'
)


def read_until(process, transcript, marker, timeout):
    deadline = time.monotonic() + timeout
    with selectors.DefaultSelector() as selector:
        selector.register(process.stdout, selectors.EVENT_READ)
        while marker not in transcript:
            remaining = deadline - time.monotonic()
            if remaining <= 0 or not selector.select(remaining):
                raise RuntimeError(f"Timed out waiting for {marker.decode().strip()}.")
            chunk = os.read(process.stdout.fileno(), 65536)
            if not chunk:
                raise RuntimeError("QEMU stopped before completing the native check.")
            transcript.extend(chunk)


def run_check(command, path):
    transcript = bytearray()
    process = subprocess.Popen(
        command, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
    )
    try:
        read_until(process, transcript, b"boughshift$ ", 45)
        process.stdin.write(CHECK_COMMAND.encode())
        process.stdin.flush()
        read_until(process, transcript, b"\nBOUGHSHIFT_NATIVE_CHECK_OK\r\n", 30)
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


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("image", type=Path)
    parser.add_argument("--check", action="store_true", help="Run the guest verification and exit.")
    parser.add_argument("--log", type=Path, help="Save the guest serial transcript in check mode.")
    parser.add_argument("--ovmf-directory", type=Path, default=Path("/usr/share/edk2/x64"))
    args = parser.parse_args()
    image = args.image.resolve(strict=True)
    firmware = args.ovmf_directory.resolve(strict=True)
    code = firmware / "OVMF_CODE.4m.fd"
    stored_variables = firmware / "OVMF_VARS.4m.fd"
    if not code.is_file() or not stored_variables.is_file():
        parser.error(f"OVMF_CODE.4m.fd and OVMF_VARS.4m.fd are required in {firmware}.")
    if args.log and not args.check:
        parser.error("--log requires --check.")

    kvm = os.access("/dev/kvm", os.R_OK | os.W_OK)
    accelerator, cpu = ("kvm", "host") if kvm else ("tcg", "max")
    with TemporaryDirectory(prefix="boughshift-vm-") as directory:
        variables = Path(directory) / "OVMF_VARS.fd"
        shutil.copyfile(stored_variables, variables)
        command = [
            "qemu-system-x86_64", "-name", "Boughshift OS Native Preview",
            "-machine", f"q35,accel={accelerator}", "-cpu", cpu, "-m", "512", "-smp", "2",
            "-drive", f"if=pflash,format=raw,readonly=on,file={code}",
            "-drive", f"if=pflash,format=raw,file={variables}",
            "-cdrom", str(image), "-boot", "order=d", "-nic", "none", "-display", "none",
        ]
        if args.check:
            run_check(command + ["-monitor", "none", "-serial", "stdio"], args.log)
            return 0
        return subprocess.call(command + ["-serial", "mon:stdio"])


if __name__ == "__main__":
    raise SystemExit(main())
