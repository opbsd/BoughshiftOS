# 2026-12-02 · Native build provenance and source verification

[Previous checkpoint](2026-12-01-native-build-tree.md) · [Phase 01](../phases/01-independent-core.md) · [Current status](../../STATUS.md)

## Revision and scope

P01-T04 started at `c6472fe4aa1783c1aebc101f4d812d63646a2b1c`. During the
work, [PR #5](https://github.com/opbsd/BoughshiftOS/pull/5) and
[PR #6](https://github.com/opbsd/BoughshiftOS/pull/6) were merged. The branch
advanced to `24ead1f205860e7b6dfa18d12afce1b8424ca851`, whose tree equals the
starting tree. The candidate builder is Git blob
`379b32e0456140b556990e247f928241bc95df4b`. The candidate workflow is
`08362d02f3070bce691a84a650d80f9bb73e1c5d`.

The [P01-T03 CI artifact](https://github.com/opbsd/BoughshiftOS/actions/runs/46762065350)
included the lock, ISO SHA-256, resolved configurations, boot report and
serial log. Its build information had the four component versions, epoch
and GCC version. The candidate expands that manifest to show the checkout
and build settings, exact project inputs, tracked host tools, locked
sources and image stage digests. CI retains the runner image, installed
package versions and build log. The hashes exclude raw environment values
from the manifest. Host libraries, headers and the broader environment can
still influence image bytes.

The builder checks the lock for the exact expected set of sources, then
verifies a private staged copy of each download before touching the
managed tree. It replaces a bad cache entry only with bytes that match the
lock. CI restores only archive and patch paths. The four Actions were pinned
to the commits resolved from their existing major tags in the official
repositories. Review pin updates in future PRs.

## Upstream checks

The seven downloaded inputs match the recorded
[`sources.lock`](../../system/native/sources.lock). The audit used GnuPG
2.4.9 and Cosign 3.1.3. Upstream authenticity for the release tarballs was
checked as follows.

- Linux 6.18.66 passes OpenPGP verification of the **decompressed** tar
  stream. Kernel.org's published fingerprint and its Web Key Directory
  agree on Greg Kroah-Hartman's key,
  `647F28654894E3BD457199BE38DBBDC86092693E`. [Kernel.org verification guide](https://www.kernel.org/signature.html)
- musl 1.2.6 passes OpenPGP verification of the **compressed** archive.
  The project release key is
  `836489290BB6B70F99FFDA0556BCDB593020450F`. The key came from the
  release site's `musl.pub`. [musl release history and signing key](https://musl.libc.org/releases.html)
- CPython 3.14.10 passes Sigstore verification against the published bundle,
  with certificate identity `hugo@python.org` and OIDC issuer
  `https://github.com/login/oauth`. The SHA-256 on the release page agrees
  with the lock. [Release page](https://www.python.org/downloads/release/python-31410/) · [Published signing identities](https://www.python.org/downloads/metadata/sigstore/)

BusyBox 1.38.0 matches the publisher's SHA-256 sidecar. The three
musl patches match fresh copies of the exact mailing-list attachments
recorded in the lock. These four checks establish published-byte
agreement over HTTPS. Publisher signatures for those four inputs remain
unverified. [BusyBox downloads](https://www.busybox.net/downloads/) · [regcomp attachment](https://www.openwall.com/lists/musl/2026/10/21/1/1) · [qsort attachment](https://www.openwall.com/lists/musl/2026/04/10/3/1) · [iconv attachment](https://www.openwall.com/lists/musl/2026/04/03/2/1)

To repeat the signed checks, set `sources` to an absolute directory
containing copies of the verified archives. Keep keys, signatures and
results outside the shared download cache.

```bash
set -euo pipefail
audit=$(mktemp -d)
export GNUPGHOME="$audit/gnupg"
mkdir -m 700 "$GNUPGHOME"
gpg --batch --auto-key-locate clear,wkd --locate-external-keys gregkh@kernel.org
curl -fsSL -o "$audit/linux.sign" https://cdn.kernel.org/pub/linux/kernel/v6.x/linux-6.18.66.tar.sign
xz -dc "$sources/linux-6.18.66.tar.xz" |
    gpg --batch --assert-signer 647F28654894E3BD457199BE38DBBDC86092693E \
        --verify "$audit/linux.sign" -
curl -fsSL -o "$audit/musl.pub" https://musl.libc.org/musl.pub
gpg --batch --import "$audit/musl.pub"
curl -fsSL -o "$audit/musl.asc" https://musl.libc.org/releases/musl-1.2.6.tar.gz.asc
gpg --batch --assert-signer 836489290BB6B70F99FFDA0556BCDB593020450F \
    --verify "$audit/musl.asc" "$sources/musl-1.2.6.tar.gz"
curl -fsSL -o "$audit/python.sigstore" https://www.python.org/ftp/python/3.14.10/Python-3.14.10.tar.xz.sigstore
cosign verify-blob --bundle "$audit/python.sigstore" \
    --certificate-identity hugo@python.org --certificate-oidc-issuer https://github.com/login/oauth \
    "$sources/Python-3.14.10.tar.xz"
```

## Local verification

The clean build used Arch Linux x86-64 on `7.3.6-arch1-2`, GCC 16.2.1,
Binutils 2.47, six jobs, UID/GID 1000, and a private copy of the seven locked
downloads. It matched the previous P01-T03 Arch image byte for byte
(`557d5767fd81d52779560b188d6656741f19ba4e65da92c7f31bc4c3a1504f5b`).
Independent hashes matched the manifest for the kernel, both initramfs
representations, EFI image, ISO and auxiliary files. The EFI executable
matched the kernel. The initramfs expanded to the expected CPIO archive,
whose embedded lock matched the checkout and artifact. The ISO passed
QEMU/OVMF UEFI, UID 1000 and Field Notes with TCG, no disk and no NIC.
The 27 engine tests and four desktop checks each on offscreen Qt and
KDE/Wayland passed.

With a corrupt copy of `musl-regcomp.patch`, the builder rejected both a
wrong-content response and a simulated download failure. Each attempt
preserved the saved tree state and the previous artifacts. The builder
also rejected missing, duplicate, malformed and extra lock entries. A real
HTTPS retry then repaired the corrupt patch, reused the completed tree, and
matched the clean build at every image stage. The verification used a
private cache, and the shared cache was read only.

## Integration and handoff

The implementation is in `tools/build_native.sh` and
`.github/workflows/checks.yml`. The native guide and testing guide describe
the evidence and cache checks. The owner authorized recurring publication of
verified changes, PR review and merge when needed. The workflow is recorded
in `AGENTS.md` and `docs/DEVELOPMENT.md`.

The candidate CI artifact must pass its ISO checksum, match the preceding
Ubuntu build on the same toolchain, and include the expanded manifest,
package inventory, build log and successful guest transcript. The review
records the result alongside the exact published revision.

Next, P01-T05 starts with the [toolchain ADR](../decisions/0003-toolchain.md).
Inventory the current compiler target, linker, sysroot and host package
dependencies against the manifest before choosing a bootstrap procedure.
