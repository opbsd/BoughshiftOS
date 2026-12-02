#!/usr/bin/env bash
set -euo pipefail
umask 022
export LC_ALL=C TZ=UTC
export SOURCE_DATE_EPOCH="${SOURCE_DATE_EPOCH:-1795996800}"
export KBUILD_BUILD_TIMESTAMP="$(date -u -d "@$SOURCE_DATE_EPOCH" '+%Y-%m-%d %T UTC')"
export KBUILD_BUILD_USER=boughshift KBUILD_BUILD_HOST=builder KBUILD_BUILD_VERSION=1

if (( $# > 1 )) || [[ ${1:-} == --help ]]; then
    printf 'Usage: %s [output-directory]\n' "$0"
    if [[ ${1:-} == --help ]]; then exit 0; fi
    exit 2
fi
if [[ $(uname -sm) != 'Linux x86_64' ]]; then
    printf 'The native preview build targets an x86-64 Linux host.\n' >&2
    exit 1
fi

build_tools=(gcc as ld ar nm objcopy objdump ranlib readelf strip make bc bison flex
    rsync patch tar xz bzip2 gzip mkfs.fat mcopy mmd xorriso)
for command in "${build_tools[@]}" bash curl flock sha256sum; do
    if ! command -v "$command" >/dev/null; then
        printf 'Build tool required: %s\n' "$command" >&2
        exit 1
    fi
done

repository="$(realpath -- "$(dirname -- "${BASH_SOURCE[0]}")/..")"
profile="$repository/system/native"
build_dir="$(realpath -m -- "${BOUGHSHIFT_NATIVE_BUILD_DIR:-$repository/build/native}")"
work="$build_dir/build-tree"
tree_state="$build_dir/.build-tree-state"
output="$(realpath -m -- "${1:-$repository/dist/native}")"
cache="$(realpath -m -- "${XDG_CACHE_HOME:-$HOME/.cache}/boughshift/native-sources")"
jobs="${JOBS:-$(nproc)}"
linux_release=linux-6.18.66
musl_release=musl-1.2.6
busybox_release=busybox-1.38.0
python_release=Python-3.14.10
patches=(musl-regcomp.patch musl-qsort.patch musl-iconv.patch)
modules=(boughshift/{__init__,demo,filesystem,workspace}.py)
for path in "$repository" "$cache" "$output"; do
    if [[ $path == "$work" || $path == "$work/"* ]]; then
        printf 'The build tree must not contain project sources, downloads or output: %s\n' "$path" >&2
        exit 1
    fi
done
mkdir -p "$build_dir"
exec 9<"$build_dir"
flock 9

if [[ -L $work || -L $tree_state ||
      ( -e $tree_state && ! -f $tree_state ) ||
      ( -e $work && ( ! -d $work || ! -f $tree_state ) ) ]]; then
    printf 'Refusing to replace an unmanaged build tree: %s\n' "$work" >&2
    exit 1
fi

staging="$(mktemp -d "$build_dir/.build-inputs.XXXXXXXX")"
download= rootfs= media= temporary_image=
cleanup() {
    rm -rf -- "$staging"
    if [[ -n $rootfs ]]; then rm -rf -- "$rootfs"; fi
    if [[ -n $media ]]; then rm -rf -- "$media"; fi
    if [[ -n $download ]]; then rm -f -- "$download"; fi
    if [[ -n $temporary_image ]]; then rm -f -- "$temporary_image"; fi
}
trap cleanup EXIT

tool_digests() {
    local tool executable digest
    for tool in "${build_tools[@]}" bash curl flock sha256sum cc1 collect2; do
        if [[ $tool == cc1 || $tool == collect2 ]]; then
            executable="$(gcc -print-prog-name="$tool")" || return
        else
            executable="$(type -P "$tool")" || return
        fi
        digest="$(sha256sum < "$executable")" || return
        printf '%s  %s\n' "${digest%% *}" "$tool"
    done
}

build_inputs() {
    local variable
    printf '%s\0' "$repository" "$work" "$PATH" "$SOURCE_DATE_EPOCH" "$(id -u)" "$(id -g)"
    while IFS= read -r variable; do
        case "$variable" in
            AR|AS|CC*|LD*|NM|OBJCOPY|OBJDUMP|RANLIB|READELF|STRIP|HOST*|CPP*|CXX*|*CFLAGS|\
            GCC_*|CPATH|C_INCLUDE_PATH|CPLUS_INCLUDE_PATH|LIBRARY_PATH|COMPILER_PATH|\
            CONFIG_SITE|CONFIG_SHELL|ac_cv_*|KBUILD_*|KCONFIG_*|\
            MAKEFLAGS|MFLAGS|ARCH|CROSS_COMPILE|LLVM*|PKG_CONFIG*)
                printf '%s\0%s\0' "$variable" "${!variable}"
                ;;
        esac
    done < <(compgen -e | sort)
}

cp -- "$profile/sources.lock" "$staging/sources.lock"
declare -A source_digests=() source_urls=()
while read -r filename digest url extra || [[ -n $filename ]]; do
    [[ -n $filename && $filename != \#* ]] || continue
    if [[ ! $filename =~ ^[a-zA-Z0-9][a-zA-Z0-9._-]*$ || ! $digest =~ ^[a-f0-9]{64}$ ||
          $url != https://?* || -n $extra || -v source_digests[$filename] ]]; then
        printf 'Invalid or duplicate source lock entry: %s\n' "$filename" >&2
        exit 1
    fi
    source_digests[$filename]="$digest"
    source_urls[$filename]="$url"
done < "$staging/sources.lock"
sources=("$linux_release.tar.xz" "$musl_release.tar.gz" "$busybox_release.tar.bz2"
    "$python_release.tar.xz" "${patches[@]}")
for filename in "${sources[@]}"; do
    if [[ ! -v source_digests[$filename] ]]; then
        printf 'Missing source lock entry: %s\n' "$filename" >&2
        exit 1
    fi
done
if (( ${#source_digests[@]} != ${#sources[@]} )); then
    printf 'Unexpected entry in the native source lock.\n' >&2
    exit 1
fi

mkdir -p "$cache" "$output"
for filename in "${sources[@]}"; do
    digest="${source_digests[$filename]}"
    verified="$staging/$filename"
    # Build from the private copy even if another build replaces the cache entry.
    if [[ ! -f $cache/$filename ]] ||
       ! cp --reflink=auto -T -- "$cache/$filename" "$verified" ||
       ! sha256sum -c --status <<< "$digest  $verified"; then
        if ! curl -q -fsSL --proto '=https' --proto-redir '=https' --retry 2 \
                -o "$verified" -- "${source_urls[$filename]}" ||
           ! sha256sum -c --status <<< "$digest  $verified"; then
            printf 'Source download or checksum failed: %s\n' "$filename" >&2
            exit 1
        fi
        download="$(mktemp "$cache/.download.XXXXXXXX")"
        cp --reflink=auto -T -- "$verified" "$download"
        mv -T -- "$download" "$cache/$filename"
        download=
    fi
    printf 'Verified source: %s\n' "$filename"
done

tool_digests > "$staging/tools.sha256"
(
    cd "$repository"
    sha256sum -- tools/build_native.sh system/native/{kernel.config,busybox.config,devices.list} "${modules[@]}"
    cd "$staging"
    sha256sum -- sources.lock
) > "$staging/project.sha256"
rootfs_digest="$(tar --sort=name --format=gnu --owner=0 --group=0 --numeric-owner --mtime=@0 \
    -C "$profile" -cf - rootfs | sha256sum)"
key="$({ build_inputs && cat "$staging/tools.sha256" "$staging/project.sha256" &&
    printf '%s\n' "$rootfs_digest"; } | sha256sum)"
key="${key%% *}"

record_inputs() {
    local head tool args
    printf 'Boughshift OS 0.1.0 native preview (x86-64)\nSource date epoch: %s\n' "$SOURCE_DATE_EPOCH"
    printf 'Build settings: LC_ALL=%s TZ=%s jobs=%s uid=%s gid=%s umask=%s\n' \
        "$LC_ALL" "$TZ" "$jobs" "$(id -u)" "$(id -g)" "$(umask)"
    printf 'Build tree fingerprint (includes paths and tracked environment): %s\n' "$key"
    printf 'Host: %s\n' "$(uname -srm)"
    if [[ -r /etc/os-release ]]; then
        sed -nE '/^(ID|VERSION_ID|BUILD_ID|IMAGE_ID|IMAGE_VERSION)=/p' /etc/os-release
    fi
    if [[ $(git -C "$repository" rev-parse --show-toplevel 2>/dev/null) == "$repository" ]] &&
       head="$(git -C "$repository" rev-parse HEAD 2>/dev/null)"; then
        printf 'Git commit: %s\nGit tree: %s\n' "$head" "$(git -C "$repository" rev-parse 'HEAD^{tree}')"
        if [[ -z $(git -C "$repository" status --porcelain --untracked-files=no) ]]; then
            printf 'Tracked checkout: clean\n'
        else
            printf 'Tracked checkout: modified\n'
        fi
    else
        printf 'Git commit: unavailable (for example, a source archive)\n'
    fi
    printf '\nHost tool versions:\n'
    for tool in "${build_tools[@]}" bash curl flock sha256sum; do
        args=--version
        case "$tool" in
            mkfs.fat) args=--help ;;
            mcopy|mmd) args=-V ;;
        esac
        printf '%s:\n' "$tool"
        # dosfstools prints its version in help and exits nonzero.
        if [[ $tool == mkfs.fat ]]; then
            { "$tool" "$args" 2>&1 || true; } | sed -n '/^mkfs.fat /p'
        else
            "$tool" "$args" 2>&1 | sed -n '1,2p'
        fi
    done
    printf '\nHost executables (SHA-256):\n'
    cat "$staging/tools.sha256"
    printf '\nProject inputs (SHA-256):\n'
    cat "$staging/project.sha256"
    printf '%s  %s\n' "${rootfs_digest%% *}" 'system/native/rootfs (normalized tar)'
    printf '\nUpstream byte verification (SHA-256 against sources.lock):\n'
    cat "$staging/sources.lock"
}
record_inputs > "$staging/build-info.txt"

previous_key=
if [[ -f $tree_state ]]; then
    previous_key="$(<"$tree_state")"
fi
# Mark the tree incomplete before changing it, while the build lock is held.
: > "$tree_state"
if [[ ${BOUGHSHIFT_NATIVE_REBUILD:-0} != 1 && -d $work && $previous_key == "$key" ]]; then
    printf 'Reusing the native build tree\n'
else
    printf 'Preparing a clean native build tree (new, changed or interrupted build)\n'
    rm -rf --one-file-system -- "$work"
fi
mkdir -p "$work/"{sources,kernel,busybox,musl-build,python}

unpack() {
    local filename="$1" directory="$2" stage
    if [[ ! -d "$work/sources/$directory" ]]; then
        stage="$(mktemp -d "$work/sources/extract.XXXXXXXX")"
        tar -xf "$staging/$filename" -C "$stage"
        mv -- "$stage/$directory" "$work/sources/$directory"
        rmdir -- "$stage"
    fi
}

# Kconfig drops options with unmet dependencies without reporting them.
check_config() {
    local requested="$1" resolved="$2" option missing=0
    while IFS= read -r option; do
        [[ $option == CONFIG_* ]] || continue
        if ! grep -qxF -- "$option" "$resolved"; then
            printf 'Requested option is missing from %s: %s
' "$resolved" "$option" >&2
            grep -E "^(# )?${option%%=*}[= ]" "$resolved" >&2 || true
            missing=1
        fi
    done < "$requested"
    return "$missing"
}

unpack "$linux_release.tar.xz" "$linux_release"
unpack "$musl_release.tar.gz" "$musl_release"
unpack "$busybox_release.tar.bz2" "$busybox_release"
unpack "$python_release.tar.xz" "$python_release"
linux="$work/sources/$linux_release"
musl="$work/sources/$musl_release"
busybox="$work/sources/$busybox_release"
python="$work/sources/$python_release"
kernel=(make -C "$linux" "O=$work/kernel" ARCH=x86)

"${kernel[@]}" headers_install "INSTALL_HDR_PATH=$work/headers"
if [[ ! -e "$musl/.boughshift-patched" ]]; then
    for patch_file in "${patches[@]}"; do
        patch --batch -d "$musl" -p1 < "$staging/$patch_file"
    done
    touch "$musl/.boughshift-patched"
fi
(
    cd "$work/musl-build"
    CC=gcc "$musl/configure" --prefix="$work/musl" --disable-shared
    make -j"$jobs"
    make install
)
compiler="$work/musl/bin/musl-gcc"
# Hosts with multiarch GCC report a glibc triplet, which CPython rejects for musl.
python_compiler="$work/python-cc"
cat > "$python_compiler" <<WRAPPER
#!/bin/sh
if [ "\$1" = --print-multiarch ]; then exit 0; fi
exec "$compiler" "\$@"
WRAPPER
chmod 0755 "$python_compiler"
uapi="-isystem $work/headers/include"

busybox_make=(make -C "$busybox" "O=$work/busybox" "CC=$compiler" "EXTRA_CFLAGS=$uapi")
env -u KCONFIG_ALLCONFIG "${busybox_make[@]}" allnoconfig
busybox_options=()
while IFS='=' read -r symbol _value; do
    busybox_options+=(--enable "${symbol#CONFIG_}")
done < "$profile/busybox.config"
"$linux/scripts/config" --file "$work/busybox/.config" "${busybox_options[@]}"
"${busybox_make[@]}" oldconfig </dev/null
check_config "$profile/busybox.config" "$work/busybox/.config"
"${busybox_make[@]}" -j"$jobs"

(
    cd "$work/python"
    if [[ ! -s Makefile ]]; then
        # CPython embeds this path in source file names and its VPATH default.
        CC="$python_compiler" CPPFLAGS="$uapi" LDFLAGS="-static" "../sources/${python##*/}/configure" \
            --prefix=/usr --disable-shared --disable-test-modules --without-ensurepip --with-pkg-config=no
    fi
    # A statically linked musl process loads its extensions as built-in modules.
    sed -i 's/^\*shared\*$/\*static\*/' Modules/Setup.stdlib
    # Regenerate the Makefile and module table together before adjusting the Makefile.
    make Makefile Modules/config.c
    # Link the shared HACL dependencies as archives to avoid duplicate objects.
    sed -Ei '/^MODULE_.*(LDFLAGS|DEPS)=/s/(LIBHACL_[A-Z0-9_]+)_LIB_SHARED/\1_LIB_STATIC/g' Makefile
    make -j"$jobs" python
)

rootfs="$(mktemp -d "$work/rootfs.XXXXXXXX")"
media="$(mktemp -d "$work/media.XXXXXXXX")"
cp -a -- "$profile/rootfs/." "$rootfs/"
# Keep guest permissions independent of the checkout's umask.
chmod -R u=rwX,go=rX "$rootfs"
mkdir -p "$rootfs/"{dev,proc,sys,tmp,home,root,usr/lib/python3.14/lib-dynload}
mkdir -p "$rootfs/usr/lib/python3.14/site-packages/boughshift"
"${busybox_make[@]}" "CONFIG_PREFIX=$rootfs" install
install -m 0755 "$work/python/python" "$rootfs/usr/bin/python3"
strip --strip-unneeded "$rootfs/usr/bin/python3"

for binary in "$rootfs/bin/busybox" "$rootfs/usr/bin/python3"; do
    if readelf -lWd "$binary" | grep -E 'INTERP|\(NEEDED\)'; then
        printf 'Unexpected dynamic link in %s\n' "$binary" >&2
        exit 1
    fi
    if grep -qaF -- "$work" "$binary"; then
        printf 'Build path found in %s\n' "$binary" >&2
        exit 1
    fi
done
rsync -a --exclude='__pycache__/' --exclude='/test/' --exclude='/idlelib/' \
    --exclude='/tkinter/' --exclude='/ensurepip/' "$python/Lib/" "$rootfs/usr/lib/python3.14/"
for module in "${modules[@]}"; do
    install -m 0644 "$repository/$module" "$rootfs/usr/lib/python3.14/site-packages/boughshift/"
done
PYTHONDONTWRITEBYTECODE=1 PYTHONHOME="$rootfs/usr" "$rootfs/usr/bin/python3" "$rootfs/usr/bin/boughshift-demo"

licenses="$rootfs/usr/share/licenses"
install -Dm0644 "$linux/COPYING" "$licenses/linux/COPYING"
install -Dm0644 "$linux/LICENSES/preferred/GPL-2.0" "$licenses/linux/GPL-2.0"
install -Dm0644 "$linux/LICENSES/exceptions/Linux-syscall-note" "$licenses/linux/Linux-syscall-note"
install -Dm0644 "$musl/COPYRIGHT" "$licenses/musl/COPYRIGHT"
install -Dm0644 "$busybox/LICENSE" "$licenses/busybox/LICENSE"
install -Dm0644 "$python/LICENSE" "$licenses/python/LICENSE"
install -Dm0644 "$staging/sources.lock" "$rootfs/usr/share/boughshift/sources.lock"

"${kernel[@]}" "KCONFIG_ALLCONFIG=$profile/kernel.config" allnoconfig
"$linux/scripts/config" --file "$work/kernel/.config" \
    --set-str INITRAMFS_SOURCE "$rootfs $profile/devices.list" \
    --set-val INITRAMFS_ROOT_UID "$(id -u)" --set-val INITRAMFS_ROOT_GID "$(id -g)"
"${kernel[@]}" olddefconfig
check_config "$profile/kernel.config" "$work/kernel/.config"
"${kernel[@]}" -j"$jobs" bzImage

kernel_image="$work/kernel/arch/x86/boot/bzImage"
efi_image="$media/efi.img"
kernel_kib=$(( ($(stat -c '%s' "$kernel_image") + 1023) / 1024 ))
efi_kib=$(( kernel_kib + 8192 ))
mkfs.fat --invariant -F 16 -n BOUGHSHIFT -C "$efi_image" "$efi_kib"
mmd -i "$efi_image" ::/EFI ::/EFI/BOOT
mcopy -i "$efi_image" "$kernel_image" ::/EFI/BOOT/BOOTX64.EFI
name=boughshift-native-0.1.0-x86_64.iso
iso_date="$(date -u -d "@$SOURCE_DATE_EPOCH" '+%Y%m%d%H%M%S00')"
temporary_image="$(mktemp "$output/.image.XXXXXXXX")"
xorriso -as mkisofs -R -V BOUGHSHIFT -uid 0 -gid 0 --set_all_file_dates "$iso_date" \
    -e efi.img -no-emul-boot \
    -o "$temporary_image" "$media"
xorriso -indev "$temporary_image" -report_el_torito plain > "$output/boot-layout.txt"
mv -- "$temporary_image" "$output/$name"
(cd "$output" && sha256sum -- "$name") > "$output/SHA256SUMS"
cp -- "$staging/sources.lock" "$output/sources.lock"
cp -- "$work/kernel/.config" "$output/kernel.config"
cp -- "$work/busybox/.config" "$output/busybox.config"
{
    printf '\nImage stages and build outputs (SHA-256):\n'
    (cd "$work/kernel" && sha256sum -- arch/x86/boot/bzImage usr/initramfs_{data.cpio,inc_data})
    (cd "$media" && sha256sum -- efi.img)
    (cd "$output" && sha256sum -- "$name" sources.lock kernel.config busybox.config boot-layout.txt)
} >> "$staging/build-info.txt"
mv -- "$staging/build-info.txt" "$output/build-info.txt"
printf '%s\n' "$key" > "$tree_state"
printf 'Image: %s/%s\n' "$output" "$name"
