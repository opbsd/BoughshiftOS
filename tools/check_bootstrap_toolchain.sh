#!/usr/bin/env bash
set -euo pipefail
umask 022
export LC_ALL=C TZ=UTC SOURCE_DATE_EPOCH=1795996800

repo="$(realpath -- "$(dirname -- "${BASH_SOURCE[0]}")/..")"
profile="$repo/system/native"
# Official buildpack-deps:bookworm, linux/amd64 manifest.
image=docker.io/library/buildpack-deps@sha256:b765161432055d7be460cd148fd0b04e2ccafde49235e0e81bf95abc08295f1b
seed=x86-64--musl--stable-2026.08-1.tar.xz
linux=linux-6.18.66
musl=musl-1.2.6
busybox=busybox-1.38.0
patches=(musl-regcomp.patch musl-qsort.patch musl-iconv.patch)
sources=("$linux.tar.xz" "$musl.tar.gz" "$busybox.tar.bz2" "${patches[@]}" "$seed")

usage() {
    printf 'Usage: %s fetch INPUTS | check INPUTS OUTPUT\n' "$0"
}

if [[ ${1:-} == --help && $# == 1 ]]; then
    usage
    exit 0
fi
case "${1:-}:$#" in
    fetch:2|check:3|build:3) ;;
    *) usage >&2; exit 2 ;;
esac
mode=$1
if [[ $mode == fetch ]]; then mkdir -p -- "$2"; fi
inputs="$(realpath -e -- "$2")"
if [[ ! -d $inputs ]]; then
    printf 'Input directory required: %s\n' "$inputs" >&2
    exit 1
fi
if [[ $mode != fetch ]]; then
    output="$(realpath -m -- "$3")"
    if [[ $output == "$inputs" || $output == "$inputs/"* ]]; then
        printf 'Output must be outside the input directory.\n' >&2
        exit 1
    fi
    mkdir -p -- "$output"
    if [[ $mode == build ]]; then
        exec 9<"$output"
        flock 9
    fi
    if [[ -n $(ls -A -- "$output") ]]; then
        printf 'An empty output directory is required: %s\n' "$output" >&2
        exit 1
    fi
fi

if [[ $mode == check ]]; then
    exec docker run --rm --platform linux/amd64 --network none --read-only \
        --cap-drop ALL --security-opt no-new-privileges \
        --env PATH=/usr/bin:/bin \
        --user "$(id -u):$(id -g)" --tmpfs /tmp:exec,mode=1777 \
        --volume "$repo:/project:ro" --volume "$inputs:/inputs:ro" \
        --volume "$output:/output" \
        "$image" /project/tools/check_bootstrap_toolchain.sh build /inputs /output
fi

if [[ $mode == fetch ]]; then
    work="$(mktemp -d "$inputs/.bootstrap-download.XXXXXXXX")"
else
    work="$(mktemp -d)"
fi
trap 'rm -rf -- "$work"' EXIT
for source in "${sources[@]}"; do
    lock="$profile/sources.lock"
    if [[ $source == "$seed" ]]; then lock="$profile/bootstrap.lock"; fi
    entry="$(awk -v source="$source" '$1 == source' "$lock")"
    read -r name digest url extra <<< "$entry"
    if [[ $entry == *$'\n'* || $name != "$source" || ! $digest =~ ^[0-9a-f]{64}$ ||
          $url != https://* || -n $extra ]]; then
        printf 'Invalid or missing lock entry: %s\n' "$source" >&2
        exit 1
    fi
    if [[ $mode == fetch && ! -e $inputs/$source ]]; then
        curl --fail --silent --show-error --location --retry 3 --proto '=https' --proto-redir '=https' \
            --output "$work/$source" "$url"
        printf '%s  %s\n' "$digest" "$work/$source" | sha256sum --check
        mv -n -- "$work/$source" "$inputs/$source"
    fi
    if [[ $mode == build ]]; then
        cp -- "$inputs/$source" "$work/$source"
        file="$work/$source"
    else
        file="$inputs/$source"
    fi
    printf '%s  %s\n' "$digest" "$file" | sha256sum --check
    printf '%s  %s\n' "$digest" "$source" >> "$work/inputs.sha256"
done
if [[ $mode == fetch ]]; then exit 0; fi

cd "$work"
mkdir sdk sysroot musl-build busybox-build evidence
sdk="$work/sdk"
sysroot="$work/sysroot"
target=x86_64-buildroot-linux-musl
cross="$sdk/bin/$target-"
cc="${cross}gcc"
readelf="${cross}readelf"
jobs="$(nproc)"
if (( jobs > 8 )); then jobs=8; fi

tar -xf "$seed" -C "$sdk" --strip-components=1
# Remove the SDK's default target headers and libc from this disposable copy.
rm -rf -- "$sdk/$target/sysroot"
if [[ $("$cc" -dumpmachine) != "$target" ||
      $("$cc" --sysroot="$sysroot" -print-sysroot) != "$sysroot" ||
      $("$cc" --sysroot="$sysroot" -print-file-name=libc.a) != libc.a ]]; then
    printf 'Unexpected compiler target or pre-existing target libc.\n' >&2
    exit 1
fi
tar -xf "$linux.tar.xz"
tar -xf "$musl.tar.gz"
tar -xf "$busybox.tar.bz2"
make -C "$linux" ARCH=x86 HOSTCC=gcc headers -j"$jobs"
# The headers target sanitizes UAPI headers. Copy the exported files only.
mkdir -p "$sysroot/usr"
(cd "$linux/usr" && find include -type f -name '*.h' -exec cp --parents -t "$sysroot/usr" {} +)
for patch in "${patches[@]}"; do
    patch --batch -d "$musl" -p1 < "$patch"
done
(
    cd musl-build
    CC="$cc --sysroot=$sysroot" CROSS_COMPILE="$cross" "../$musl/configure" \
        --target="$target" --prefix=/usr --disable-shared --disable-wrapper
    # The seed ranlib otherwise timestamps the archive's symbol index.
    musl_make=(make "AR=${cross}ar -D" "RANLIB=${cross}ranlib -D")
    "${musl_make[@]}" -j"$jobs"
    "${musl_make[@]}" "DESTDIR=$sysroot" install
)

{
    printf 'Expected build image: %s\n' "$image"
    printf '\nBuild environment packages:\n'
    dpkg-query -W -f='${binary:Package}\t${Version}\n'
    printf '\nHost GCC target, sysroot and paths:\n'
    gcc -dumpmachine
    gcc -print-sysroot
    gcc -print-search-dirs
    ld -V
    printf '\nTarget compiler and linker:\n'
    "$cc" --version
    "$cc" -dumpmachine
    "$cc" -print-sysroot
    "$cc" --sysroot="$sysroot" -print-sysroot
    "$cc" --sysroot="$sysroot" -print-search-dirs
    "${cross}ld" -V
    printf '\nHost dependencies of cross compiler, assembler and linker:\n'
    ldd "$cc" "$cc.br_real" "$("$cc" -print-prog-name=cc1)" \
        "$("$cc" -print-prog-name=collect2)" "${cross}as" "${cross}ld"
    printf '\nRecipe and configuration inputs (SHA-256):\n'
    (cd "$repo" && sha256sum tools/check_bootstrap_toolchain.sh \
        system/native/{bootstrap.lock,sources.lock,busybox.config})
} > evidence/bootstrap-info.txt
cp -- inputs.sha256 evidence/

check_link() {
    local trace=$1 file resolved
    for file in crt1.o libc.a; do
        if ! grep -qxF "$sysroot/usr/lib/$file" "$trace"; then
            printf 'Missing rebuilt sysroot input in %s: %s\n' "$trace" "$file" >&2
            return 1
        fi
    done
    while IFS= read -r file; do
        [[ $file == /* ]] || continue
        resolved="$(realpath -e -- "$file")" || return 1
        if [[ $resolved != "$sysroot/usr/lib/"* && $resolved != "$sdk/lib/gcc/$target/"* ]]; then
            printf 'Unexpected absolute link input in %s: %s\n' "$trace" "$resolved" >&2
            return 1
        fi
    done < "$trace"
}

cat > abi-probe.c <<'EOF'
#include <features.h>
#include <linux/version.h>
#include <stdio.h>

#if defined(__GLIBC__) || !defined(__x86_64__)
#error Unexpected libc or architecture
#endif

int main(void)
{
    return puts("x86_64 musl bootstrap probe") < 0 || LINUX_VERSION_CODE == 0;
}
EOF
"$cc" --sysroot="$sysroot" -c -o abi-probe.o abi-probe.c
"$cc" --sysroot="$sysroot" -static -Wl,-t -o evidence/abi-probe abi-probe.o > evidence/probe-link.txt
"$cc" --sysroot="$sysroot" -M abi-probe.c > evidence/probe-headers.txt
grep -qF "$sysroot/usr/include/stdio.h" evidence/probe-headers.txt
grep -qF "$sysroot/usr/include/linux/version.h" evidence/probe-headers.txt
check_link evidence/probe-link.txt

busybox_make=(make -C "$busybox" "O=$work/busybox-build" ARCH=x86_64 HOSTCC=gcc
    "CROSS_COMPILE=$cross" "CC=$cc --sysroot=$sysroot")
env -u KCONFIG_ALLCONFIG "${busybox_make[@]}" allnoconfig
options=()
while IFS='=' read -r option value; do
    [[ $option == CONFIG_* ]] || continue
    options+=(--set-val "${option#CONFIG_}" "$value")
done < "$profile/busybox.config"
"$linux/scripts/config" --file busybox-build/.config "${options[@]}"
"${busybox_make[@]}" oldconfig </dev/null
while IFS= read -r option; do
    [[ $option == CONFIG_* ]] || continue
    if ! grep -qxF -- "$option" busybox-build/.config; then
        printf 'Missing BusyBox configuration option: %s\n' "$option" >&2
        exit 1
    fi
done < "$profile/busybox.config"
"${busybox_make[@]}" -j"$jobs"
sed -n 's/^LOAD //p' busybox-build/busybox_unstripped.map > evidence/busybox-link.txt
check_link evidence/busybox-link.txt
install -m 0755 busybox-build/busybox evidence/busybox
install -m 0644 busybox-build/.config evidence/busybox.config

for name in abi-probe busybox; do
    "$readelf" -hlWdV "evidence/$name" > "evidence/$name.elf"
    if grep -Eq 'INTERP|\(NEEDED\)|GLIBC_' "evidence/$name.elf" ||
       ! grep -Eq 'Machine:.*X86-64' "evidence/$name.elf"; then
        printf 'Expected a static x86-64 ELF: %s\n' "$name" >&2
        exit 1
    fi
done
evidence/abi-probe | tee evidence/probe-runtime.txt
evidence/busybox sh -c 'test "$(uname -m)" = x86_64 && printf "BusyBox shell and uname OK\n"' |
    tee evidence/busybox-runtime.txt
tar --sort=name --mtime="@$SOURCE_DATE_EPOCH" --owner=0 --group=0 --numeric-owner \
    -C "$sysroot" -cf evidence/sysroot.tar usr
(cd evidence && sha256sum abi-probe busybox sysroot.tar) > SHA256SUMS
cp -a -- evidence/. "$output/"
install -m 0644 SHA256SUMS "$output/SHA256SUMS"
