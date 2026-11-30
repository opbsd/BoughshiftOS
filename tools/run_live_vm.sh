#!/usr/bin/env bash
set -euo pipefail

if (( $# != 1 )) || [[ $1 == --help ]]; then
    printf 'Usage: %s boughshift-live.iso\n' "$0"
    if [[ ${1:-} == --help ]]; then
        exit 0
    fi
    exit 2
fi

image="$(realpath -e -- "$1")"
firmware="/usr/share/edk2/x64"
state="$(mktemp -d)"
trap 'rm -rf -- "$state"' EXIT
cp -- "$firmware/OVMF_VARS.4m.fd" "$state/OVMF_VARS.fd"

qemu-system-x86_64 \
    -name 'Boughshift OS Live' -machine q35,accel=kvm -cpu host -smp 4 -m 4096 \
    -drive "if=pflash,format=raw,readonly=on,file=$firmware/OVMF_CODE.4m.fd" \
    -drive "if=pflash,format=raw,file=$state/OVMF_VARS.fd" \
    -cdrom "$image" -boot order=d -device virtio-vga \
    -device qemu-xhci -device usb-tablet \
    -audiodev pipewire,id=audio -device ich9-intel-hda -device hda-output,audiodev=audio \
    -display gtk -nic none
