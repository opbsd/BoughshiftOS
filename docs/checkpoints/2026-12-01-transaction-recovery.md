# 2026-12-01 · Workspace transaction recovery

[Previous checkpoint](2026-12-01-workspace-guards.md) · [Roadmap](../../ROADMAP.md) · [Current status](../../STATUS.md)

## Source and publication

The session started on `project-roadmap` at
`ba9d854cf3658c647287941c1963084119b94902`. PR #1 was open and mergeable at
that head. `origin/main` was `ba417f0aeae65c025db4e24870539ad375ee4d2d`.
The owner asked for verified changes to be published to the GitHub project.
The guard, conflict acknowledgement and roadmap were published on
`codex/workspace-hardening` in draft
[PR #2](https://github.com/opbsd/BoughshiftOS/pull/2), based on the head
of [PR #1](https://github.com/opbsd/BoughshiftOS/pull/1).

P05-T02 verification used base `dbe49597a48a220dc724925956ad0ac82c605e1a`
and the patch to [the engine](../../boughshift/workspace.py) and
[the tests](../../tests/test_workspace.py), SHA-256
`b559e739e68a6a920412cf1cd1624e4c66b9802e4014bb78df0467f801fd5bc7`.
The engine file SHA-256 was
`84659068eb25ec39f8815183ca377d114fbaa99b06490a3955a339234eb376b8`.

## Recovery and path protection

- An error saving the pending catalog can leave an orphan journal before
  Main changes. The engine now checks the persisted catalog after a save
  error. It removes the transaction directory when the catalog confirms
  that it is unreferenced. It retains a journal when the catalog names it
  or the engine cannot read the catalog. A directory sync can fail after
  the catalog replacement.
- Apply, Undo and Recovery acquire the store's catalog lock and then an
  advisory lock on the open Main directory. They verify the directory's
  identity after taking the lock. A second cooperating operation waits
  before reading Main and then rechecks its plan. A process exit releases
  these locks. Separate catalogs keep separate recovery state. A disposable
  two-store probe confirmed that the second store could apply a disjoint
  change after the first exited with a pending journal. Use a single store
  for shared Main recovery.
- Recover from the originating catalog after addressing the I/O error or
  freeing space. Recovery compares affected paths with the journal before
  restoring data. When it sees an unexpected edit, it preserves the edit
  and leaves the transaction pending for inspection.
- For descriptor-relative path protection, keep Main and validated parent
  directories open and walk relative components without following links.
  Validate directory and entry identities and perform staging, replace,
  unlink and cleanup relative to those handles. Retain the expected
  fingerprint checks at writes and preserve pending recovery on ambiguity.
  Advisory locks cover cooperating clients. Changes from independent
  editors between a final check and replacement remain a filesystem race.
  P05-T04 tracks implementation and refusal tests for the path handling.

## Verification

- The starting recovery filter passed **3** tests. The final suite passed
  **27** tests, including exit after publishing pending, after the last
  Main write, and after the committed catalog. Exit before commit restored
  the original Main inventory and catalog. Exit after commit retained the
  applied versions and supported Undo. An existing test covers exit inside
  an atomic copy. Tests also cover catalog save failures on either side of
  replacement, lock contention with another Store instance, and a detected
  external edit during Apply. The orphan-journal and independent-store
  regressions both failed on the previous engine as expected. The first
  concurrency harness run passed a file object directly to `os.fstat`.
  The corrected harness checks its descriptor and confirms that a
  nonblocking lock attempt would block.
- A separate offline QEMU 11.1.3/KVM guest used host Linux `7.3.6-arch1-2`,
  static CPython 3.14.10 and a disposable 24 MiB virtio ext4 disk. The probe
  ran as UID 1000. The disk was formatted with `mkfs.ext4 -m 0` and mounted
  with `noatime`. The probe allocated a separate filler file with
  `os.posix_fallocate` and checked `statvfs().f_bavail == 0` at each failure
  boundary. With the store on ext4 and Main in RAM, the unpatched
  engine returned errno 28 and left an unreferenced journal. The patched
  engine returned the same error, preserved Main and the trial, removed
  the journal, and could retry after space was freed.
- With Main on ext4 and the store in RAM, the probe exhausted the disk
  after the first Main write. Both Apply and immediate recovery hit errno
  28. The catalog kept its pending journal. After freeing space, a new
  Store recovered both files, cleared pending, and passed Apply and Undo.
- The desktop checks passed **4** each on Qt offscreen and KDE/Wayland
  with Python 3.14.10 and PySide6 6.12.0. The native ISO was built with the
  existing locked-input work directory and the changed engine. Its SHA-256
  `fb018081f281cbdac88867896b136a3b152525b5bba6e028397cd79610b4d9ea`
  verified. QEMU/OVMF booted it and passed Field Notes as UID 1000.
- The temporary evidence root is `/tmp/boughshift-p05-t02.Mjozrx29`.
  `before.log` and `after.log` are the ext4 probe transcripts.
  `native-out/` contains the verified ISO, checksum and UEFI serial log.
  Physical power loss, network filesystems and descriptor-relative path
  hardening were outside this pass.

## Resumption

P05-T03 owns catalog and journal versions, interrupted migrations, legacy
fixtures, downgrade behavior, and cleanup policy for transaction directories
left by a process exit before publication. Start with
`python -m unittest discover -s tests -v -k recorded_branch` and inventory
the actual reader and writer fields. Baseline integration remains P00-T06.
