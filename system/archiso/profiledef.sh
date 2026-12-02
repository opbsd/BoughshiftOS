#!/usr/bin/env bash

iso_name="rootweave"
iso_version="$(date -u --date="@${SOURCE_DATE_EPOCH:-$(date +%s)}" +%Y.%m.%d)"
iso_label="ROOTWEAVE_${iso_version//./}"
iso_publisher="RootWeave"
iso_application="RootWeave Live"
install_dir="rootweave"
arch="x86_64"
buildmodes=('iso')
bootmodes=('uefi.systemd-boot')
pacman_conf="pacman.conf"
airootfs_image_type="squashfs"
airootfs_image_tool_options=('-comp' 'zstd' '-Xcompression-level' '15' '-b' '1M')
file_permissions=(
    ["/etc/shadow"]="0:0:400"
)
