# Known issues and limits

IDs are stable. Severity describes the consequence in the stated scope. Types
distinguish reproduced bugs, fixes awaiting integration, functional limits,
open risks and housekeeping. A risk needs a targeted test before it is called
a confirmed bug. Closed entries retain their evidence. Source and artifact
revisions are in the [internal baseline](checkpoints/2026-12-01-internal-baseline.md).

## Baseline and release

### BSH-001

**Medium · Reconciliation · Closed · Git/CI**\
[PR #1](https://github.com/opbsd/BoughshiftOS/pull/1) and
[PR #2](https://github.com/opbsd/BoughshiftOS/pull/2) merged in order. P00-T06
recorded the exact revisions, resulting tree and passing checks.

### BSH-002

**Low · Fixed · Closed · Documentation**\
The earlier public roadmap linked to an absent native base checkpoint.
The integrated roadmap links the committed
[native verification checkpoint](checkpoints/2026-11-30-native-verification.md).
P00-T06 recorded integration.

### BSH-017

**High for release · Governance · Blocked · Licensing**\
MIT is selected for project-authored code and documentation. License adoption
and package declarations await permission for the existing contributor work.
The preview copies upstream notices and license text. Upstream components
retain their own terms. P00-T07 tracks adoption and P12-T01 tracks the
attribution and corresponding-source audit.

### BSH-018

**Low · Housekeeping · Closed · Repository**\
P00-T06 retained tracked `.directory` as presentation metadata for KDE. It
sets the folder icon to `folder-build`.

### BSH-019

**Medium · Documentation · Mitigated on `main` · Releases**\
The public prerelease body describes an x86-64 live ISO without identifying
its Arch base. The current README distinguishes the Arch image from the
independent preview. Verify against the
[release](https://github.com/opbsd/BoughshiftOS/releases/tag/v2026.11.30) and
[historical build record](checkpoints/2026-11-30-live-image.md).
P00-T06 integrated the README clarification. Future release labeling is P12-T03.

### BSH-020

**Medium · Fixed · Closed · Build/workspace**\
The integrated changes address checkout LF policy, multiarch GCC and static CPython,
BusyBox login and Unix sockets, Kconfig validation, portable OVMF lookup,
re-Apply/Undo baseline, killed-write cleanup, long names and CI. See the
[native verification checkpoint](checkpoints/2026-11-30-native-verification.md)
and [candidate comparison](https://github.com/opbsd/BoughshiftOS/compare/ba417f0...ba9d854).
Local engine, build and VM checks passed. Windows execution remains unverified.
P00-T06 recorded integration.

### BSH-022

**Medium · Supply-chain risk · Open with mitigations · Build/CI**\
P01-T04 records the build inputs and verifies the source lock on every
build. The [source audit](checkpoints/2026-12-02-native-provenance.md#upstream-checks)
verifies publisher signatures for Linux, musl and CPython. BusyBox and the
three patches have publisher-side byte checks. The workflow pins its
Actions and captures runner package versions. Runner package versions still
float, the Python job installs a dependency range, and publisher evidence
is reviewed separately when changing the source lock. P12-T01 and P12-T02
cover release evidence, signing and security updates.

P01-T05 pins the separate bootstrap environment and SDK by digest. The
SDK was checked against the publisher's SHA-256 sidecar. See the
[bootstrap evidence](checkpoints/2026-12-02-bootstrap-toolchain.md#revision-and-inputs).

## Native preview

### BSH-003

**Medium · Fix verified and integrated · ISO reproducibility**\
Two CI runs on the same source tree produced distinct ISO digests. Both
artifacts pass their recorded checksums. The extracted EFI images are
identical. Only 26 bytes differ in directory and Rock Ridge timestamp
records. The primary volume creation and modification times already match.
The [P01-T01 controls](checkpoints/2026-12-01-native-reproducibility.md#clock-only-iso-control)
confirmed clock-dependent ISO directory and Rock Ridge timestamps and
UID/GID-dependent Rock Ridge ownership with an unchanged EFI payload.
P01-T02 normalizes both. Fixed-payload repacks and clean builds matched under
clock and UID/GID changes on one Ubuntu host. See the
[normalization checkpoint](checkpoints/2026-12-01-native-normalization.md).

### BSH-004

**Medium · Fix verified and integrated · Initramfs reproducibility**\
Two clean builds of the frozen baseline at different work paths produced
different initramfs payloads. The archives agree on entry order, owners,
modes and times. The stripped static CPython executable contains the
absolute build prefix, which accounts for the changed archive content.
See the [P01-T01 comparison](checkpoints/2026-12-01-native-reproducibility.md#work-path-variation-in-the-clean-pair).
P01-T02 configures CPython by relative path and rejects executables that
contain the work path. Builds at paths of different lengths matched. See the
[normalization checkpoint](checkpoints/2026-12-01-native-normalization.md).

### BSH-005

**Medium · Fix verified and integrated · Build cache**\
The old builder reused extracted sources, a musl patch marker and the CPython
Makefile after locked inputs changed. P01-T03 ties the managed work tree to
the source lock, builder, native configuration and tracked build tools and
rebuilds incomplete trees. A changed-patch build and the retry after an
interruption passed the image and offline guest checks.
See the [build tree checkpoint](checkpoints/2026-12-01-native-build-tree.md).
One instance is confirmed. A work tree configured by the builder before
P01-T02 keeps absolute CPython paths, and the new executable check stops the
build instead of packaging it.

### BSH-006

**Low · Verification gap · Closed for audited host · Desktop**\
The previous native checkpoint lacked a Wayland rerun. All four desktop
checks passed on Arch KDE/Wayland at the audited revision. The check stubs
the external folder opener. P04-T03 covers opening through the actual native
guest desktop and checking themes and scaling.

### BSH-007

**Medium · Verification gap · Open · Hardware and boot**\
Native UEFI and Field Notes passed in QEMU using OVMF without Secure Boot.
There is no physical hardware or Secure Boot evidence. Verify supported
firmware and hardware in P11-T01/P11-T02 and gate release claims in P12-T03.

### BSH-008

**Medium · Functional limit · Open · Packages**\
The native image is assembled by a build script and has no Boughshift package
manager, repository or package update mechanism. Inspect [the build](../tools/build_native.sh).
The Arch recipe packages the host app. Resolution is Phase 02.

### BSH-009

**Medium · Functional limit · Open · Installation**\
Native init provides a RAM session, and the automated VM has no disk.
Install, persistent user data and disk boot are Phase 03 deliverables.

### BSH-010

**Medium · Functional limit · Open · Graphics and audio**\
The native image contains a serial console and imports the workspace engine.
Dynamic Qt, compositor, audio and desktop runtime are absent. Resolution is
Phase 04. Host Wayland evidence and the Arch ISO serve as earlier references.

### BSH-023

**Medium · Compatibility limit · Open · Native runtime and media**\
The Arch build succeeded, while CPython configure reported that this
musl/GCC target falls outside its upstream supported tiers. The ISO boots as
UEFI optical media. xorriso warns the outer tree lacks `/EFI/BOOT`, which
matters for file-copy USB workflows. Qualify runtime scope in P01-T06 and
P01-T09, and media and physical boot in P11-T01.

### BSH-024

**Low · Fix verified and integrated · Build reproducibility**\
BusyBox formats its build timestamp with local time, so the host time zone
changed the version banner even with a fixed `SOURCE_DATE_EPOCH`. A build with
`TZ=Europe/Rome` differed from a `TZ=UTC` build by 4 initramfs bytes in
`bin/busybox`. The build script now exports `TZ=UTC`, and a build called with
`TZ=Europe/Rome` matched the others. See the
[final candidate](checkpoints/2026-12-01-native-normalization.md#final-candidate).

## Workspace

### BSH-011

**Medium · Engine fix verified locally · Client integration open · Conflict handling**\
Copying Main into Branch makes the two versions agree. Later Branch edits
can still conflict against the original base. The engine can now explicitly
prepare a reviewed Branch version for one Trial and advance its baseline
on Apply. P05-T01 verified this behavior across branches, later edits and
Undo. The current desktop still blocks selection of conflicting paths.
Client support is P05-T06. See the
[engine contract](FEATURES.md#acknowledging-a-conflict).

### BSH-012

**Medium · Functional limit · Open · Storage use**\
Branch and Trial each copy a full tree. Plans, payloads and transaction
backups use additional space. Measure realistic projects and defined failure
behavior in P05-T05.

### BSH-013

**Medium · Functional limit · Open · File types**\
The inventory rejects symlinks and special files. VCS metadata is skipped.
Empty-directory changes and file/directory replacements are outside current
integration semantics. Existing tests cover symlink and collision refusal.
Resolution is P05-T04.

### BSH-014

**Medium · Functional limit · Open · File metadata**\
Fingerprints cover content and ordinary mode bits. User ownership,
timestamps, ACLs, xattrs and hardlink identity are outside the current copy
contract. Inspect `_read_file` and `copy_file`. Resolution is P05-T04.

### BSH-015

**High for concurrent access · Risk · Open · Path integrity**\
Path and fingerprint checks are followed by path-based operations. Parent
replacement between check and use may bypass intended guarantees. P05-T02
verified that an advisory Main-directory lock serializes live operations
from cooperating stores. It also checked that recovery preserves an
external edit detected before the next write. Descriptor-relative path
operations and the remaining race tests are tracked in P05-T04. See the
[path protection plan](checkpoints/2026-12-01-transaction-recovery.md#recovery-and-path-protection).

### BSH-016

**High for user data · Risk · Open · Transactions and compatibility**\
P05-T02 verified process exits, live competing stores and real ENOSPC in both
the catalog and Main filesystem. Recovery requires the originating store's
catalog. Power loss across a storage boundary, cleanup after an exit before
journal publication, and catalog migration policy remain open. Older pending
journals can lack the current transaction staging name. P05-T03 tracks the
format and cleanup policy. See the
[transaction checkpoint](checkpoints/2026-12-01-transaction-recovery.md).

### BSH-021

**High · Fixed and verified · Closed · Stale deletion**\
In a disposable project, branch a Main file, delete it in Branch and prepare
that selected deletion. Create a directory at the same path in Branch or
Trial after preparation. On public Main and the PR head, Apply returned one
and deleted the Main file in both cases. `Store.apply`
previously compared only the file maps for the selected deletion and treated
the directory as absent. P00-T05 checks directory entries as well. Both
regressions now require `StaleTrialError` before Main, the pending journal or
the branch baseline changes. See the
[verification checkpoint](checkpoints/2026-12-01-workspace-guards.md).
