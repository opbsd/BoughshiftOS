#!/usr/bin/env bash
set -euo pipefail
umask 022

if (( $# < 2 )); then
    printf 'Usage: %s WORKSPACE configure | WORKSPACE build [-j JOBS] | WORKSPACE package\n' "$0" >&2
    exit 2
fi

repo="$(realpath -- "$(dirname -- "${BASH_SOURCE[0]}")/..")"
work="$(realpath -e -- "$1")"
shift
case "$1" in
    configure|build|package) ;;
    *) printf 'Unsupported Firefox source command: %s\n' "$1" >&2; exit 2 ;;
esac
for directory in source sysroot bootlin host-tools/usr obj state home; do
    test -d "$work/$directory"
done

exec bwrap --unshare-net --unshare-ipc --unshare-pid --die-with-parent --clearenv \
    --ro-bind /usr /usr --symlink usr/bin /bin --symlink usr/lib /lib --symlink usr/lib /lib64 \
    --ro-bind-try /etc/ld.so.cache /etc/ld.so.cache \
    --proc /proc --dev /dev --tmpfs /tmp \
    --ro-bind "$work/source" /source --ro-bind "$work/sysroot" /target \
    --ro-bind "$work/bootlin" /sdk --ro-bind "$work/host-tools/usr" /tools \
    --ro-bind "$repo/system/native/firefox/source-build.mozconfig" /recipe/mozconfig \
    --bind "$work/obj" /obj --bind "$work/state" /state --bind "$work/home" /home/build \
    --setenv HOME /home/build --setenv PATH /tools/bin:/usr/bin \
    --setenv CC 'clang --gcc-install-dir=/sdk/lib/gcc/x86_64-buildroot-linux-gnu/15.3.0' \
    --setenv CXX 'clang++ --gcc-install-dir=/sdk/lib/gcc/x86_64-buildroot-linux-gnu/15.3.0' \
    --setenv HOST_CC clang --setenv HOST_CXX clang++ \
    --setenv WASM_CC 'clang -resource-dir=/tools/lib/clang/23' \
    --setenv WASM_CXX 'clang++ -resource-dir=/tools/lib/clang/23' \
    --setenv CARGO_NET_OFFLINE true --setenv MACH_NO_WRITE_TIMES 1 \
    --setenv MACH_BUILD_PYTHON_NATIVE_PACKAGE_SOURCE none --setenv MOZCONFIG /recipe/mozconfig \
    --setenv MOZBUILD_STATE_PATH /state --setenv LC_ALL C.UTF-8 --setenv TZ UTC \
    --setenv MOZ_BUILD_DATE 20261204000000 --setenv SOURCE_DATE_EPOCH 1796342400 \
    --setenv PKG_CONFIG_LIBDIR /target/usr/lib/x86_64-linux-gnu/pkgconfig:/target/usr/lib/pkgconfig:/target/usr/share/pkgconfig \
    --setenv LDFLAGS '-Wl,-rpath-link,/target/usr/lib/x86_64-linux-gnu -Wl,-rpath-link,/target/lib/x86_64-linux-gnu' \
    --chdir /source ./mach "$@"
