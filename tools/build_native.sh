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
for command in "${build_tools[@]}" curl flock; do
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

build_inputs() {
    local tool executable variable
    printf '%s\0' "$repository" "$work" "$PATH" "$SOURCE_DATE_EPOCH" "$(id -u)" "$(id -g)"
    sha256sum -- "$repository/tools/build_native.sh" "$profile/"{sources.lock,kernel.config,busybox.config,devices.list} || return
    for tool in "${build_tools[@]}"; do
        executable="$(type -P "$tool")" || return
        sha256sum -- "$executable" || return
    done
    for tool in cc1 collect2; do
        executable="$(gcc -print-prog-name="$tool")" || return
        sha256sum -- "$executable" || return
    done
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

key="$(build_inputs | sha256sum)"
key="${key%% *}"
mkdir -p "$cache" "$output"

while read -r filename digest url; do
    [[ -n $filename && $filename != \#* ]] || continue
    if ! (cd "$cache" && sha256sum -c --status <<< "$digest  $filename"); then
        download="$(mktemp "$cache/download.XXXXXXXX")"
        if ! curl -fsSL --retry 2 -o "$download" "$url" ||
           ! sha256sum -c --status <<< "$digest  $download"; then
            rm -- "$download"
            printf 'Source download or checksum failed: %s\n' "$filename" >&2
            exit 1
        fi
        mv -- "$download" "$cache/$filename"
    fi
    printf 'Verified source: %s\n' "$filename"
done < "$profile/sources.lock"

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
        tar -xf "$cache/$filename" -C "$stage"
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

unpack linux-6.18.66.tar.xz linux-6.18.66
unpack musl-1.2.6.tar.gz musl-1.2.6
unpack busybox-1.38.0.tar.bz2 busybox-1.38.0
unpack Python-3.14.10.tar.xz Python-3.14.10
linux="$work/sources/linux-6.18.66"
musl="$work/sources/musl-1.2.6"
busybox="$work/sources/busybox-1.38.0"
python="$work/sources/Python-3.14.10"
kernel=(make -C "$linux" "O=$work/kernel" ARCH=x86)

"${kernel[@]}" headers_install "INSTALL_HDR_PATH=$work/headers"
if [[ ! -e "$musl/.boughshift-patched" ]]; then
    for patch_file in musl-regcomp.patch musl-qsort.patch musl-iconv.patch; do
        patch --batch -d "$musl" -p1 < "$cache/$patch_file"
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
trap 'rm -rf -- "$rootfs" "$media"' EXIT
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
for module in __init__ demo filesystem workspace; do
    install -m 0644 "$repository/boughshift/$module.py" "$rootfs/usr/lib/python3.14/site-packages/boughshift/"
done
PYTHONDONTWRITEBYTECODE=1 PYTHONHOME="$rootfs/usr" "$rootfs/usr/bin/python3" "$rootfs/usr/bin/boughshift-demo"

licenses="$rootfs/usr/share/licenses"
install -Dm0644 "$linux/COPYING" "$licenses/linux/COPYING"
install -Dm0644 "$linux/LICENSES/preferred/GPL-2.0" "$licenses/linux/GPL-2.0"
install -Dm0644 "$linux/LICENSES/exceptions/Linux-syscall-note" "$licenses/linux/Linux-syscall-note"
install -Dm0644 "$musl/COPYRIGHT" "$licenses/musl/COPYRIGHT"
install -Dm0644 "$busybox/LICENSE" "$licenses/busybox/LICENSE"
install -Dm0644 "$python/LICENSE" "$licenses/python/LICENSE"
install -Dm0644 "$profile/sources.lock" "$rootfs/usr/share/boughshift/sources.lock"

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
cp -- "$profile/sources.lock" "$output/sources.lock"
cp -- "$work/kernel/.config" "$output/kernel.config"
cp -- "$work/busybox/.config" "$output/busybox.config"
{
    printf 'Boughshift OS 0.1.0 native preview (x86-64)\nSource date epoch: %s\n' "$SOURCE_DATE_EPOCH"
    printf 'Linux 6.18.66, musl 1.2.6 with locked patches, BusyBox 1.38.0, CPython 3.14.10\n'
    printf 'Host compiler: %s\n' "$(gcc --version | sed -n '1p')"
} > "$output/build-info.txt"
printf '%s\n' "$key" > "$tree_state"
printf 'Image: %s/%s\n' "$output" "$name"
