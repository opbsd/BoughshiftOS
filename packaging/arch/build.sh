#!/usr/bin/env bash
set -euo pipefail

if (( $# > 2 )) || [[ ${1:-} == --help ]]; then
    printf 'Usage: %s [git-ref] [output-directory]\n' "$0"
    if (( $# > 2 )); then
        exit 2
    fi
    exit 0
fi

repository="$(git -C "$(dirname -- "${BASH_SOURCE[0]}")" rev-parse --show-toplevel)"
revision="$(git -C "$repository" rev-parse --verify --end-of-options "${1:-HEAD}^{commit}")"
output="$(realpath -m -- "${2:-$repository/dist/arch}")"
scratch="$(mktemp -d)"
trap 'rm -rf -- "$scratch"' EXIT
mkdir -p -- "$output"

git -C "$repository" show "$revision:packaging/arch/PKGBUILD" > "$scratch/PKGBUILD"
git -C "$repository" archive --format=tar --prefix=boughshift-source/ "$revision" -- \
    README.md pyproject.toml boughshift tests packaging/arch/io.github.opbsd.BoughshiftOS.desktop \
    | gzip -n > "$scratch/boughshift-source.tar.gz"

export SOURCE_DATE_EPOCH="$(git -C "$repository" show -s --format=%ct "$revision")"
archive_digest="$(sha256sum -- "$scratch/boughshift-source.tar.gz")"
export BOUGHSHIFT_SOURCE_SHA256="${archive_digest%% *}"
printf 'Source commit %s\nSource archive SHA-256 %s\n' "$revision" "$BOUGHSHIFT_SOURCE_SHA256"

cd "$scratch"
BUILDDIR="$scratch" SRCDEST="$scratch" PKGDEST="$output" makepkg --log
