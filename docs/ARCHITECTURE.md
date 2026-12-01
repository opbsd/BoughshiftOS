# Architecture

See the [verified revision and checks](../STATUS.md), [feature specifications](FEATURES.md)
and [decision records](decisions/README.md).

## Current architecture

```mermaid
flowchart LR
    Desktop["PySide6 Qt Widgets on a Linux host"] --> Engine["Python workspace engine"]
    Demo["Field Notes console demo"] --> Engine
    Engine --> State["Local workspace state and transaction journals"]
    Engine --> Main["User-selected Main directory"]
    Build["Linux build host and checksum-locked upstream sources"] --> Image["UEFI ISO with Linux EFI stub and initramfs"]
    Image --> Guest["BusyBox init and UID 1000 serial shell"]
    Guest --> Demo
```

- **Host desktop.** [The launcher](../boughshift/__main__.py) selects the state
  location. [Qt Widgets](../boughshift/desktop.py) renders review and
  confirmation and dispatches operations through workers. Desktop folder
  opening uses Qt platform services. The same engine drives the console demo.
- **Workspace engine.** [Store](../boughshift/workspace.py) coordinates
  registration, copies, review, plans, Apply, Undo, and recovery. The
  [filesystem layer](../boughshift/filesystem.py) inventories regular files and
  directories, fingerprints content with SHA-256 and ordinary access bits, and
  provides checked paths and durable writes. An advisory flock serializes
  clients sharing one store. Apply, Undo and Recovery also lock the open Main
  directory to serialize live operations from cooperating stores on a local
  filesystem. Recovery state belongs to one catalog. Use one store per Main
  for workflows that depend on recovery after process exit.
- **Native build.** [The build script](../tools/build_native.sh) uses the host
  GCC and build tools. It validates the seven inputs in
  [sources.lock](../system/native/sources.lock), builds Linux 6.18.66,
  musl 1.2.6 with three locked patches, BusyBox 1.38.0 and CPython 3.14.10,
  checks static linkage for the two guest binaries, and packages an embedded
  initramfs plus an EFI System Partition image in a UEFI optical ISO.
- **Native boot.** UEFI launches Linux via its EFI stub. Early init as root
  mounts devtmpfs, proc, sysfs and tmpfs and creates a home for UID/GID 1000
  before handing over to BusyBox init. The serial console automatically starts
  that regular user. The root password entry is locked. The preview runs in
  RAM. The VM test attaches no disk or network and uses standard OVMF without
  Secure Boot. The kernel enables Unix sockets for group lookup.
- **Historical prototype.** [Archiso](../system/archiso/README.md) provides the
  separate Arch-based Plasma image, with an [Arch package](../packaging/arch/README.md)
  for the app. It is the historical graphical workflow reference.

### State and privilege boundaries

- Main is user-owned and can be an ordinary local folder. A Branch is a
  writable full copy. `base.json` records the initial file map and optional
  `applied_base` entries advance the baseline on Apply. `null` in the
  overlay represents a deletion.
- `catalog.json` stores projects, branches, pending/last transaction IDs and
  trial references. A trial contains the `preview`, a reviewed `payload`
  and `plan.json` with expected Main state and before/after fingerprints.
  Explicit [conflict acknowledgement](FEATURES.md#acknowledging-a-conflict)
  selects a reviewed Branch version for that plan and uses the existing
  Apply and Undo journal format.
- A transaction keeps before/after copies and `journal.json`. Main writes
  follow durable staging and a pending record. Apply updates only the plan
  paths. Latest Undo checks the expected applied state, and recovery refuses
  unexpected project edits. Atomic replacement is per file. Readers can
  observe intermediate states during a multi-file Apply.
- Catalogs and journals are internal JSON. The branch-origin fields are
  backward-optional, and a general schema/migration contract is still open.
- Qt, the engine and software started from a trial run with the user's normal
  privileges. A trial provides a separate working tree. Execution isolation
  would require a separate policy and mechanism.

## Target architecture

The directions below inform design work. Current support is recorded in STATUS.

- **Boot and runtime.** Start on upstream Linux, x86-64 and UEFI. Keep kernel
  options configurable. Evaluate alternatives after the installed boot and
  recovery paths work. Select a desktop ABI, toolchain and service supervisor
  through the [libc](decisions/0002-libc.md), [toolchain](decisions/0003-toolchain.md)
  and [init](decisions/0004-init.md) ADRs.
- **Build and software delivery.** Define a Boughshift-owned build graph, recipe
  and package metadata, native binary repositories, signatures, verified
  updates, recovery and eventual source builds and self-hosting. Evaluate
  existing package engines. A rolling Stable and Testing model is proposed,
  with Experimental subject to capacity. [Package ecosystem](decisions/0005-package-ecosystem.md) ·
  [Release model](decisions/0008-release-model.md)
- **Storage and installation.** Evaluate Btrfs as the first default and ext4 as
  a supported alternative when ready. Model system deployments, machine
  configuration, durable service state and user data separately. Define
  installer ownership, mount policies, boot entries and recovery.
  [ADR-006](decisions/0006-filesystem.md)
- **Desktop and compatibility.** Build a Wayland-first stack around dynamic
  CPython, Qt and a source-built runtime. Evaluate KDE Plasma and PipeWire as
  first defaults and preserve alternate sessions. Account for driver, browser,
  development and gaming compatibility before advertising support.
  [ADR-007](decisions/0007-desktop.md)
- **User control.** GUI, CLI and text files share inspectable schemas and state
  ownership. An unprivileged client requests narrowly scoped privileged work
  from an authorized backend. Explore Rust, Python and Qt according to the
  component's performance, integration and maintenance requirements. Keep
  diagnostics voluntary and local by default. [ADR-009](decisions/0009-privileges.md)
- **Profile architecture under evaluation.** Use a common package and update
  base with versioned profile inputs and a shared installer. Apply managed
  settings through their owning backends. Evaluate the ownership and validation
  boundaries in the [profile direction](PROFILES.md).
- **Transactions and variants.** Package and settings backends own validation,
  mutation and recovery. Timeline receives their event records. System
  Branching operates on coherent deployments and only imports explicitly
  compatible configuration through the relevant backend.
