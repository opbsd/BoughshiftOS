#!/usr/bin/env bash
set -euo pipefail
export LC_ALL=C

if (( $# < 1 || $# > 2 )) || [[ $1 == --help ]]; then
    printf 'Usage: %s boughshift-package [output-directory]\n' "$0"
    if [[ ${1:-} == --help ]]; then
        exit 0
    fi
    exit 2
fi

repository="$(realpath -- "$(dirname -- "${BASH_SOURCE[0]}")/..")"
package="$(realpath -e -- "$1")"
output="$(realpath -m -- "${2:-$repository/dist/live}")"
package_metadata="$(pacman -Qp -- "$package")"
if [[ $package_metadata != 'boughshift '* ]]; then
    printf 'Expected a Boughshift Arch package, got %s\n' "$package_metadata" >&2
    exit 2
fi

profile="$repository/system/archiso"
workspace="$(mktemp -d "${TMPDIR:-/var/tmp}/boughshift-live.XXXXXXXX")"
printf 'Build workspace: %s\n' "$workspace"
mkdir -p -- "$workspace/local" "$workspace/output" "$output"
chmod 0755 "$workspace"
tar -C "$repository" --sort=name --mtime=@0 --owner=0 --group=0 --numeric-owner \
    -cf - system/archiso tools/build_live.sh | gzip -n > "$workspace/profile.tar.gz"
install -m 0644 -- "$package" "$workspace/local/${package##*/}"
repo-add "$workspace/local/boughshift-local.db.tar.gz" "$workspace/local/${package##*/}"
cat "$profile/pacman.conf" > "$workspace/pacman.conf"
cat >> "$workspace/pacman.conf" <<CONFIG

[boughshift-local]
SigLevel = Optional TrustedOnly
Server = file://$workspace/local
CONFIG

mkarchiso -v -C "$workspace/pacman.conf" -w "$workspace/work" -o "$workspace/output" "$profile"
images=("$workspace/output/"*.iso)
if (( ${#images[@]} != 1 )) || [[ ! -f ${images[0]} ]]; then
    printf 'Expected one ISO in %s\n' "$workspace/output" >&2
    exit 1
fi
image="${images[0]}"
name="${image##*/}"
evidence="$workspace/output/${name%.iso}"
mkdir -- "$evidence"

xorriso -osirrox on -indev "$image" -extract /boughshift/pkglist.x86_64.txt "$evidence/packages.x86_64.txt"
xorriso -indev "$image" -report_el_torito plain > "$evidence/boot-layout.txt"
{
    printf 'Build tool: %s\n' "$(pacman -Q archiso)"
    printf 'Build command: '
    printf '%q ' mkarchiso -v -C "$workspace/pacman.conf" -w "$workspace/work" -o "$workspace/output" "$profile"
    printf '\nLocal package: %s\n' "$package_metadata"
    (cd "$(dirname -- "$package")" && sha256sum -- "${package##*/}")
} > "$evidence/build-info.txt"
mv -- "$workspace/profile.tar.gz" "$evidence/"
cp -- "$profile/pacman.conf" "$evidence/mirrors.conf"
(cd "$workspace/output" && sha256sum -- "$name") > "$evidence/SHA256SUMS"

mv -- "$image" "$output/"
mkdir -p -- "$output/${name%.iso}"
cp -- "$evidence/"* "$output/${name%.iso}/"
rm -rf -- "$workspace"
printf 'Image: %s/%s\n' "$output" "$name"
