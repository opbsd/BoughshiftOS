# Known issues and limits

IDs are stable. Severity describes the consequence in the stated scope. Types
distinguish reproduced bugs, fixes awaiting integration, functional limits,
open risks and housekeeping. A risk needs a targeted test before it is called
a confirmed bug. Closed entries retain their evidence. Source and artifact
revisions are in the [baseline checkpoint](checkpoints/2026-12-01-baseline-reconciliation.md).

## Baseline and release

### BSH-001

**Medium · Reconciliation · Open · Git/CI**\
[PR #1](https://github.com/opbsd/BoughshiftOS/pull/1) is open and mergeable. It
adds 11 commits beyond public Main. Query its current refs and checks before
choosing the owner-approved route. Resolution is P00-T06.

### BSH-002

**Low · Fixed on candidate · Awaiting integration · Documentation**\
The roadmap on public Main links to an absent native base checkpoint. Inspect
`git show origin/main:ROADMAP.md`. The branch links the committed
[native verification checkpoint](checkpoints/2026-11-30-native-verification.md).
Resolution is P00-T06.

### BSH-017

**High for release · Governance · Blocked · Licensing**\
Public Main and the candidate have no project license file or package license
declaration. GitHub reports no detected license. The preview copies upstream
notices and license text, while a full source and redistribution audit is open.
The owner should choose the intended policy after checking rights over
contributions and the release contents. Compare a permissive license such as
MIT or Apache-2.0 and reciprocal terms such as GPL-3.0-or-later for original
project code. Upstream components retain their own terms. P00-T07 records the
owner decision. P12-T01 gates distribution on the obligation and attribution audit.

### BSH-018

**Low · Housekeeping · Open · Repository**\
Tracked `.directory` sets the KDE icon to `folder-build`. Inspect
`git show HEAD:.directory`. Confirm owner intent during P00-T06 before
removing a tracked file.

### BSH-019

**Medium · Documentation · Mitigated locally · Releases**\
The public prerelease body describes an x86-64 live ISO without identifying
its Arch base. The current README distinguishes the Arch image from the
independent preview. Verify against the
[release](https://github.com/opbsd/BoughshiftOS/releases/tag/v2026.11.30) and
[historical build record](checkpoints/2026-11-30-live-image.md).
Public reconciliation is P00-T06 and future release labeling is P12-T03.

### BSH-020

**Medium · Fixed on candidate · Awaiting integration · Build/workspace**\
The candidate addresses checkout LF policy, multiarch GCC and static CPython,
BusyBox login and Unix sockets, Kconfig validation, portable OVMF lookup,
re-Apply/Undo baseline, killed-write cleanup, long names and CI. See the
[native verification checkpoint](checkpoints/2026-11-30-native-verification.md)
and [candidate comparison](https://github.com/opbsd/BoughshiftOS/compare/ba417f0...ba9d854).
Local engine, build and VM checks passed. Windows execution remains unverified.
Resolution is P00-T06.

### BSH-022

**Medium · Supply-chain risk · Open · Build/CI**\
Native builds verify locked SHA-256 digests, while upstream authenticity
evidence and a complete host build manifest are absent from the job. Actions
use mutable major-version tags, runner package versions float, and the Python
job installs a dependency range. Existing controls include read-only workflow
permissions and checkout without persisted credentials. Capture exact inputs
and evaluate action pinning and trust provenance in P01-T04. P12-T01 and
P12-T02 cover release evidence, signing and security updates.

## Native preview

### BSH-003

**Medium · Confirmed bug · Open · ISO reproducibility**\
Two CI runs on the same source tree produced distinct ISO digests. Both
artifacts pass their recorded checksums. The extracted EFI images are
identical. Only 26 bytes differ in directory and Rock Ridge timestamp
records. The primary volume creation and modification times already match.
Reproduce with the [artifact comparison](TESTING.md#reproducibility).
Resolution is P01-T01 and P01-T02.

### BSH-004

**Medium · Risk · Open · Build reproducibility**\
Initramfs staging contains filesystem times, and artifacts can depend on
paths, IDs, file ordering or toolchain. This pair of CI artifacts does not
demonstrate a difference inside the EFI image or initramfs. Test clean builds
with varied root paths, clocks and UIDs before assigning other causes.
Resolution is P01-T01.

### BSH-005

**Medium · Confirmed by code inspection · Open · Build cache**\
The download cache is digest-verified. The extracted-source and generated
build tree is independent of that digest. The script reuses existing source
directories, a musl patched marker and the CPython Makefile. A changed input
can therefore be verified on download yet skipped by the reused work tree.
Use a fresh build directory after changing inputs. P01-T03 owns an isolated
cold, warm and changed-input before/after test and the invalidation policy.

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

**High · Fixed and verified locally · Awaiting integration · Stale deletion**\
In a disposable project, branch a Main file, delete it in Branch and prepare
that selected deletion. Create a directory at the same path in Branch or
Trial after preparation. On public Main and the PR head, Apply returned one
and deleted the Main file in both cases. `Store.apply`
previously compared only the file maps for the selected deletion and treated
the directory as absent. P00-T05 checks directory entries as well. Both
regressions now require `StaleTrialError` before Main, the pending journal or
the branch baseline changes. See the
[verification checkpoint](checkpoints/2026-12-01-workspace-guards.md).
