#!/usr/bin/env bash
set -euo pipefail
umask 022
export LC_ALL=C TZ=UTC SOURCE_DATE_EPOCH=1795996800

repo="$(realpath -- "$(dirname -- "${BASH_SOURCE[0]}")/..")"
# Same official Bookworm linux/amd64 build environment as the musl bootstrap.
image=docker.io/library/buildpack-deps@sha256:b765161432055d7be460cd148fd0b04e2ccafde49235e0e81bf95abc08295f1b
seed=x86-64--glibc--stable-2026.08-1.tar.xz
lock="$repo/system/native/desktop-abi.lock"

usage() {
    printf 'Usage: %s fetch INPUTS | check INPUTS OUTPUT [--qt-wayland|--pyside6|--firefox]\n' "$0"
}

fixture=()
case "${1:-}:$#" in
    --help:1) usage; exit 0 ;;
    fetch:2|check:3|build:3) ;;
    check:4|build:4)
        case "$4" in
            --qt-wayland|--pyside6|--firefox) fixture=("$4") ;;
            *) usage >&2; exit 2 ;;
        esac
        ;;
    *) usage >&2; exit 2 ;;
esac
mode=$1
if [[ $mode == fetch ]]; then mkdir -p -- "$2"; fi
inputs="$(realpath -e -- "$2")"
test -d "$inputs"

entry="$(awk -v seed="$seed" '$1 == seed' "$lock")"
read -r name digest url extra <<< "$entry"
if [[ $entry == *$'\n'* || $name != "$seed" || ! $digest =~ ^[0-9a-f]{64}$ ||
      $url != https://* || -n $extra ]]; then
    printf 'Invalid or missing lock entry: %s\n' "$seed" >&2
    exit 1
fi

if [[ $mode == fetch ]]; then
    if [[ ! -e $inputs/$seed ]]; then
        download="$(mktemp -d "$inputs/.desktop-abi-download.XXXXXXXX")"
        trap 'rm -rf -- "$download"' EXIT
        curl --fail --silent --show-error --location --retry 3 --connect-timeout 15 --max-time 180 \
            --proto '=https' --proto-redir '=https' --output "$download/$seed" "$url"
        (cd "$download" && printf '%s  %s\n' "$digest" "$seed" | sha256sum --check)
        mv -n -- "$download/$seed" "$inputs/$seed"
    fi
    cd "$inputs"
    printf '%s  %s\n' "$digest" "$seed" | sha256sum --check
    exit
fi

output="$(realpath -m -- "$3")"
if [[ $output == "$inputs" || $output == "$inputs/"* ]]; then
    printf 'Output must be outside the input directory.\n' >&2
    exit 1
fi
mkdir -p -- "$output"
if [[ $mode == check ]]; then
    exec docker run --rm --platform linux/amd64 --network none --read-only \
        --cap-drop ALL --security-opt no-new-privileges \
        --env PATH=/usr/bin:/bin \
        --user "$(id -u):$(id -g)" --tmpfs /tmp:exec,mode=1777 \
        --volume "$repo:/project:ro" --volume "$inputs:/inputs:ro" \
        --volume "$output:/output" \
        "$image" /project/tools/check_desktop_abi.sh build /inputs /output "${fixture[@]}"
fi

exec 9<"$output"
flock 9
if [[ -n $(ls -A -- "$output") ]]; then
    printf 'An empty output directory is required: %s\n' "$output" >&2
    exit 1
fi

work="$(mktemp -d)"
trap 'rm -rf -- "$work"' EXIT
cd "$work"
cp -- "$inputs/$seed" "$seed"
printf '%s  %s\n' "$digest" "$seed" | tee inputs.sha256 | sha256sum --check
mkdir sdk evidence
tar -xf "$seed" -C sdk --strip-components=1
target=x86_64-buildroot-linux-gnu
cross="$work/sdk/bin/$target-"
gcc_runtime="$work/sdk/$target/lib64"
sysroot="$work/sysroot"
# Stage the locked SDK sysroot outside the compiler directory and use it explicitly.
mv -- "sdk/$target/sysroot" "$sysroot"
cc=("${cross}gcc" "--sysroot=$sysroot")
cxx=("${cross}g++" "--sysroot=$sysroot")
readelf="${cross}readelf"
interpreter=/lib64/ld-linux-x86-64.so.2
[[ $("${cc[@]}" -dumpmachine) == "$target" ]]
[[ $("${cc[@]}" -print-sysroot) == "$sysroot" ]]

cat > desktop-abi-c.c <<'C'
#include <gnu/libc-version.h>
#include <linux/version.h>
#include <pthread.h>
#include <stdio.h>
#include <unistd.h>

#if !defined(__GLIBC__) || !defined(__x86_64__)
#error Expected x86-64 glibc headers
#endif

static void *check_thread(void *argument)
{
    return argument;
}

int main(void)
{
    pthread_t thread;
    void *result;
    int sentinel;
    if (pthread_create(&thread, NULL, check_thread, &sentinel) ||
        pthread_join(thread, &result) || result != &sentinel)
        return 1;

    return printf("C probe: glibc %s, UAPI %u, UID %lu\n",
                  gnu_get_libc_version(), LINUX_VERSION_CODE,
                  (unsigned long)getuid()) < 0;
}
C
cat > desktop-abi-cxx.cc <<'CXX'
#include <features.h>
#include <iostream>
#include <stdexcept>
#include <vector>

#if !defined(__GLIBC__) || !defined(__x86_64__)
#error Expected x86-64 glibc headers
#endif

int main()
{
    const std::vector<int> values{17, 25};
    try {
        return values.at(values.size());
    } catch (const std::out_of_range &) {
        std::cout << "C++ probe: exception caught, sum " << values[0] + values[1] << '\n';
        return std::cout ? 0 : 1;
    }
}
CXX

runtime="$work/runtime"
mkdir -p "$runtime/"{lib64,usr/lib64,usr/bin}
install -m 0755 "$sysroot$interpreter" "$runtime$interpreter"
install -m 0644 "$sysroot/lib/"{libc.so.6,libm.so.6,libgcc_s.so.1} "$runtime/lib64/"
install -m 0644 "$sysroot/usr/lib/libstdc++.so.6" "$runtime/usr/lib64/"
# The SDK also carries copies of these GCC runtimes in its linker search path.
cmp "$gcc_runtime/libgcc_s.so.1" "$runtime/lib64/libgcc_s.so.1"
cmp "$gcc_runtime/libstdc++.so.6" "$runtime/usr/lib64/libstdc++.so.6"

"${cc[@]}" -M -pthread desktop-abi-c.c > evidence/c-headers.txt
"${cxx[@]}" -M desktop-abi-cxx.cc > evidence/cxx-headers.txt
grep -qF "$sysroot/usr/include/gnu/libc-version.h" evidence/c-headers.txt
grep -qF "$sysroot/usr/include/linux/version.h" evidence/c-headers.txt
grep -qF "$sysroot/usr/include/features.h" evidence/cxx-headers.txt
# GCC can embed header filenames in C++ library assertion strings.
compile_flags=(-Wall -Wextra -Werror "-ffile-prefix-map=$work=/build/rootweave-desktop-abi")
"${cc[@]}" "${compile_flags[@]}" -pthread -c -o c.o desktop-abi-c.c
"${cxx[@]}" "${compile_flags[@]}" -c -o cxx.o desktop-abi-cxx.cc
"${cc[@]}" -pthread -Wl,-t -o "$runtime/usr/bin/desktop-abi-c" "$work/c.o" > evidence/c-link.txt
"${cxx[@]}" -Wl,-t -o "$runtime/usr/bin/desktop-abi-cxx" "$work/cxx.o" > evidence/cxx-link.txt

"$runtime$interpreter" --list-diagnostics | awk '/^path.system_dirs/' > evidence/loader-paths.txt
loader=("$runtime$interpreter" --inhibit-cache --library-path "$runtime/lib64:$runtime/usr/lib64")
for language in c cxx; do
    trace="evidence/$language-link.txt"
    startup_found=0
    libc_found=0
    while IFS= read -r file; do
        [[ $file == /* ]] || continue
        resolved="$(realpath -e -- "$file")"
        case "$resolved" in
            "$sysroot/usr/lib/crt1.o"|"$sysroot/usr/lib/Scrt1.o") startup_found=1 ;;
            "$sysroot/usr/lib/libc.so") libc_found=1 ;;
            "$sysroot/"*|"$work/sdk/lib/gcc/$target/"*|"$work/$language.o") ;;
            "$gcc_runtime/libgcc_s.so"|"$gcc_runtime/libgcc_s.so.1"|"$gcc_runtime/"libstdc++.so.6.*) ;;
            *) printf 'Unexpected link input: %s\n' "$resolved" >&2; exit 1 ;;
        esac
    done < "$trace"
    if (( ! startup_found || ! libc_found )); then
        printf 'Target startup objects or libc missing from %s\n' "$trace" >&2
        exit 1
    fi
    binary="$runtime/usr/bin/desktop-abi-$language"
    elf="evidence/$language.elf"
    "$readelf" -hlWdV "$binary" > "$elf"
    grep -Eq 'Machine:.*X86-64' "$elf"
    grep -Fq "Requesting program interpreter: $interpreter]" "$elf"
    grep -Eq '\(NEEDED\).*\[libc\.so\.6\]' "$elf"
    grep -q 'GLIBC_' "$elf"
    # Guest execution uses the default loader paths. Reject an embedded override.
    if grep -Eq '\((RPATH|RUNPATH)\)' "$elf"; then
        printf 'Unexpected ELF library search path: %s\n' "$binary" >&2
        exit 1
    fi
    "${loader[@]}" --list "$binary" | tee "evidence/$language-loader.txt"
    awk -v root="$runtime/" '$2 == "=>" && index($3, root) != 1 { exit 1 }' \
        "evidence/$language-loader.txt"
    "${loader[@]}" "$binary" | tee "evidence/$language-runtime.txt"
done
grep -Eq '\(NEEDED\).*\[libstdc\+\+\.so\.6\]' evidence/cxx.elf
grep -q 'GLIBCXX_' evidence/cxx.elf

{
    printf 'Expected build image: %s\n' "$image"
    printf '\nTarget compiler, sysroot and linker:\n'
    "${cc[@]}" --version
    "${cc[@]}" -dumpmachine
    "${cc[@]}" -print-sysroot
    "${cc[@]}" -print-search-dirs
    "${cross}ld" -V
    printf '\nRecipe and lock (SHA-256):\n'
    (cd "$repo" && sha256sum tools/check_desktop_abi.sh system/native/desktop-abi.lock)
} > evidence/desktop-abi-info.txt
cp -- inputs.sha256 evidence/
mkdir -p "$runtime/usr/share/rootweave/desktop-abi"
(
    cd "$runtime"
    sha256sum lib64/* usr/lib64/* usr/bin/* > usr/share/rootweave/desktop-abi/files.sha256
)
cp -- "$runtime/usr/share/rootweave/desktop-abi/files.sha256" evidence/
runtime_roots=(lib64 usr)
case "${fixture[0]:-}" in
    --qt-wayland|--pyside6)
        binding=()
        if [[ ${fixture[0]} == --pyside6 ]]; then
            binding=(--pyside6)
            runtime_roots+=(opt)
        fi
        python3 "$repo/tools/prepare_qt_wayland.py" build \
            "$inputs" "$sysroot" "$runtime" "$work/evidence" "${cxx[0]}" "${binding[@]}"
        runtime_roots+=(etc)
        ;;
    --firefox)
        python3 "$repo/tools/prepare_firefox.py" build \
            "$inputs" "$sysroot" "$runtime" "$work/evidence" "$readelf"
        runtime_roots+=(etc opt)
        ;;
esac
tar --sort=name --mtime="@$SOURCE_DATE_EPOCH" --owner=0 --group=0 --numeric-owner \
    -C "$runtime" -cf evidence/runtime.tar "${runtime_roots[@]}"
(cd evidence && sha256sum runtime.tar > SHA256SUMS)
cp -a -- evidence/. "$output/"
