# Feature specifications

The status applies to each capability. **Implemented** ships in the current
workspace app. **Experimental** is available for limited evaluation.
**Planned** has a roadmap phase. **Proposed** needs a scope or approval decision.
**Deferred** awaits justified demand and prerequisites. See
[STATUS.md](../STATUS.md) for executable evidence.

## Integration Trials

**Status** · Implemented in the host app. The independent console demo is Experimental.
Explicit conflict acknowledgement is implemented in the engine. Client
integration and scale improvements are Planned.

- **Purpose and requirements.** Branch a regular folder without Git, compare
  Main/Branch/base, select regular-file changes, rehearse in a real folder,
  and complete guarded Apply, Undo, and Recovery. The preview combines
  current Main with the selection. Apply integrates only the reviewed paths.
- **Dependencies and risks.** The workspace engine owns plans and journals.
  Local filesystem semantics and external writers affect recovery. Trials
  provide ordinary workspace folders and run at the user's normal privileges.
  See [known limits](KNOWN_ISSUES.md) and [Phase 05](phases/05-workspace-engine.md).
- **MVP and verification.** Field Notes selects the CSS, keeps the newer Main
  headline and conflicting route, leaves the unselected note and new build
  output in their respective workspaces, and restores the original CSS on Undo.
  Run conflict, stale plan, interrupted operation, and selective Apply cases.
- **Later.** Desktop and CLI conflict acknowledgement, realistic scale and
  copy-on-write/reflink with fallback, plus integration with file managers,
  IDEs and agents through shared engine operations.

### Acknowledging a conflict

When Main and Branch diverge on a regular-file path, a client can let the
user review both sides and explicitly select the Branch version for one
trial. The Branch version can be a file or a deletion. Pass the selected path
and its `Change` from `Store.review` to `Store.prepare`, using the
`acknowledged_conflicts` keyword. `Change.acknowledgeable` identifies eligible
conflicts. Prepare checks the path and both fingerprints against a fresh
review. It refuses incompatible file types, unselected conflicts and stale
acknowledgements.

Prepare leaves Main and the branch baseline as they were. Apply advances
the baseline for the applied paths in the source branch only. Undo restores
the previous Main versions and the previous baseline entries for that branch.
Other branches keep their own baselines. The desktop currently keeps all
conflicts unselectable. [P05-T06](phases/05-workspace-engine.md#milestone-p05-m02--scale-and-integration)
tracks the client workflow.

## System Branching

**Status** · Planned in [Phase 08](phases/08-system-branching.md).

- **Purpose and requirements.** Create bootable system variants to try
  updates, kernels, drivers and configuration. Compare, promote, discard
  and roll back variants. Import only supported, compatible settings.
- **Dependencies and risks.** Requires native package transactions, disk and
  recovery layout, and boot entries. Evaluate Btrfs snapshots and subvolumes
  and transactional deployments. Separate the OS, machine configuration,
  persistent service state and user data. Package databases, dependencies
  and ABI must remain coherent through migration and rollback.
- **MVP and verification.** On a disposable VM disk, stage one signed update
  into a separate deployment, boot and promote it, then test failed boot,
  rollback, and preserved user data. Check package database and service state.
- **Later.** Compare deployment inventories and import specifically supported
  settings through their owning backends, with compatibility checks and audit events.

## Control Center

**Status** · Planned in [Phase 06](phases/06-user-control.md).

- **Purpose and requirements.** Expose inspectable advanced settings through
  modular GUI, CLI and text configuration backed by the same validation.
  When applicable show the diff, affected files and services, privileges,
  risks, reversibility and recovery steps before authorization.
- **Dependencies and risks.** Requires settings schemas, scoped privileged
  actions and service ownership. Changes by outside tools may stale a plan.
  Keep the GUI unprivileged and document recovery when a setting is irreversible.
- **MVP and verification.** Offer one supported service or power setting.
  Compare GUI and CLI plans, deny unauthorized requests, recheck stale plans,
  and verify Apply and rollback both through the shared backend.
- **Later.** Extend modules to kernel, boot, drivers, CPU/GPU, memory, storage,
  networking, firewall, privacy, services, processes, audio, desktop, window
  managers, permissions, packages, updates, performance, energy and apps.

## Timeline

**Status** · Planned in [Phase 07](phases/07-system-timeline.md).

- **Purpose and requirements.** Record managed install, update, removal,
  service, settings and profile operations. Make the before/after state and
  known cause inspectable. Link supported recovery and system variants.
- **Dependencies and risks.** Producers must emit versioned events with a
  consistent transaction ID. Preserve privacy and define retention. Coverage
  and reversal depend on each producer's contract.
- **MVP and verification.** Record one package and one settings change
  locally. Inspect their outcomes and use the owning backend to reverse a
  supported change. Verify restart, failed transaction, duplicates and redaction.
- **Later.** Correlate deployment changes, filter and compare history, and
  provide optional redacted diagnostic export.

## Profiles

**Status** · Planned in [Phase 06](phases/06-user-control.md).

- **Purpose and requirements.** Make supported service, performance, energy,
  desktop, network, application and policy settings portable and reversible.
  Expose conflicts and unsupported keys during validation and preview.
- **Dependencies and risks.** Requires shared settings backends and a versioned
  schema. Imported profiles can contain incompatible or sensitive values.
  Measure the outcome of proposed tuning.
- **MVP and verification.** Export, import, preview and reverse one settings
  profile. Confirm round-trip metadata, conflict diagnostics and exact changed
  settings. Measure impact where the profile makes performance claims.
- **Later.** Evaluate Gaming, Development, Battery, Privacy, Minimal,
  Workstation and Custom templates from observed workloads and user needs.

## Inspector

**Status** · Planned in [Phase 09](phases/09-inspector-security.md).

- **Purpose and requirements.** Explain process trees, resource use and
  connections. Later report supported file access, service activity,
  permissions and configuration changes with explicit coverage.
- **Dependencies and risks.** Evaluate procfs, cgroups, namespaces, audit,
  eBPF and Linux Security Modules at the correct privilege level. Limit
  collection and opt-in logging. Document observation, logging, isolation,
  and enforcement as independent capabilities.
- **MVP and verification.** Show verified process and connection details
  available to a regular user. Test ownership, denied access, exit races,
  and overhead without collecting unrelated user data.
- **Later.** Add scoped, opt-in telemetry collection on the local machine,
  audit correlation and separately authorized policy or isolation controls.

## Composer

**Status** · Planned in [Phase 10](phases/10-composer.md).

- **Purpose and requirements.** Describe custom image inputs in a declarative
  manifest for kernel, packages, desktop/window manager, drivers, services,
  themes, settings, profiles and included applications. Reuse official build
  infrastructure and enforce schema and signing boundaries.
- **Dependencies and risks.** Requires native packages, installer, recipes,
  profile schemas and provenance. Unsupported mixes and secret-bearing
  manifests must produce actionable validation errors.
- **MVP and verification.** Export and validate one manifest, build an
  installable ISO, and compare the resulting VM's installed state with it.
- **Later.** Expand component choices, offer reusable templates and record
  which manifests produce reproducible builds.

## Package Ecosystem

**Status** · Planned in [Phase 02](phases/02-package-ecosystem.md).
`bshpkg` is a proposed frontend name.

- **Purpose and requirements.** Supply dependency resolution, versions,
  signed independent repositories, integrity checks, file ownership,
  configuration handling, conflicts, transactions, isolated builds and
  recovery. Evaluate mature engines before designing a new one.
- **Dependencies and risks.** Requires a supported toolchain, ABI
  and trusted metadata. Review key lifecycle, stale metadata, interrupted
  transactions, unsafe package paths, and recovery of database and files.
- **MVP and verification.** Build fixtures, install, update and remove signed
  packages in a disposable guest. Verify conflicts, invalid signatures,
  rollback and interrupted recovery. Preserve supported user configuration.
- **Later.** Add source build options, Timeline and System Branching
  integration, and commands such as `install`, `remove`, `update`, `search`,
  `build`, `inspect`, `history`, `rollback`, and `install --preview`.

## Boughshift Desktop

**Status** · Deferred in [Phase 13](phases/13-desktop-evolution.md).

- **Purpose and requirements.** Evaluate optional, customizable desktop
  components after a reliable independent desktop and ecosystem exist.
- **Dependencies and risks.** Requires the Phase 04 foundation and a verified
  unmet need. Maintaining a shell, extension and theme ecosystem is a
  long-term commitment. Preserve alternate desktops and accessibility.
- **MVP and verification.** If justified, prototype one optional module.
  Test keyboard operation, themes, upgrades and switching it off.
- **Later.** Consider panel, launcher, widgets, window management, shortcuts,
  appearance, extensions and local automation. A complete shell requires
  a separate decision and maintenance plan.

## Proposed backlog

Evaluate benefit, originality, overlap with existing software, and lifetime
maintenance cost before promoting any idea to a phase.

- **Configuration Lab.** Reversible experiments using settings backends
  and deployment previews. Compare overlap with Control Center and System Branching.
- **Permission Studio.** Review and change supported application policies
  with visible enforcement and reversibility. Depends on ADR-009 and Inspector policy.
- **Configuration Portability.** Export selected settings and reproduce them
  on a compatible system. Depends on versioned Profiles and secret redaction.
- **System Explain.** Explain provenance and dependencies of managed packages,
  services and settings. Depends on package metadata and Timeline.
- **Automation Engine.** Local user-defined events and rules with scoped
  authority and diagnostics. Evaluate existing schedulers and event tools first.
