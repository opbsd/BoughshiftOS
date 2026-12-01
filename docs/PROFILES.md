# System profiles

Balanced is the primary configuration and the development reference. Qualify
the main independent system before expanding the supported profile set. The
[vision](../VISION.md#product-direction) records this priority. [Phase 03](phases/03-installable-system.md)
owns the shared installer foundation and [Phase 06](phases/06-user-control.md)
owns the planned [managed settings profile capability](FEATURES.md#profiles).
Installer selection and the individual profile definitions are future design
scope. Their candidate phases identify integration points after the existing
gates pass.

## Initial lineup

Profile IDs identify requirements and can survive a display-name change.
The product direction selects Balanced as the priority. Each concrete
profile definition and its installer integration are Proposed, with
implementation status TODO. All depend on a supported common core, the
shared installer and an explicit contract for managed settings.

### PROFILE-001 · Balanced

Provide a practical general-purpose default for users who need a working system
without choosing specialized policies. Use it as the reference for installation,
updates, recovery, desktop compatibility and later profile comparisons.

- **Dependencies and candidate scope.** P03 installer and P04 desktop
  qualification, with P06 for managed overrides.
- **Risks and decisions.** Choose the initial package and service defaults,
  desktop baseline and measurements. Optional conveniences may increase
  footprint and maintenance.
- **Verification.** Exercise fresh install, boot, update and recovery on the
  declared matrix and record baseline resource use and representative workflows.
  [Roadmap](../ROADMAP.md) · [Phase 11](phases/11-hardware-compatibility.md)

### PROFILE-002 · Privacy

Reduce unwanted communication and exposure by default. Give the user a
reviewable account of network-active components and allow explicit opt-in
where the underlying services support it.

- **Dependencies and candidate scope.** P06 network and service ownership,
  a Phase 03 install integration decision and optional Phase 09 observation.
- **Risks and decisions.** Classify expected traffic, including updates,
  time sync and connectivity checks. Decide how user-selected services interact
  with policy. Application behavior may require independent enforcement.
- **Verification.** Measure traffic during declared install, idle and update
  scenarios, explain destinations, and verify that opting into a service
  changes only the supported policy. [Inspector](FEATURES.md#inspector)

### PROFILE-003 · Performance

Offer workload-specific tuning when ordinary defaults leave measurable gains.
Keep the tradeoffs in power, temperature, responsiveness and stability visible.

- **Dependencies and candidate scope.** P06 managed settings and P11 hardware
  measurements. Choose supported workload and hardware combinations before
  including installer selection.
- **Risks and decisions.** Select tuning knobs, workloads and acceptable
  regression thresholds. Tuning may degrade battery life or other workloads.
- **Verification.** Compare against Balanced under repeatable workloads and
  verify restoration of the prior settings. [Phase 11](phases/11-hardware-compatibility.md)

### PROFILE-004 · Minimal

Serve users who need a smaller install and lower resource use. Retain the
installation, update and recovery services needed for a supported system.

- **Dependencies and candidate scope.** Phase 02 package relationships,
  Phase 03 install and recovery, and P11 footprint evidence. Validate the
  component selection against the P06 profile contract.
- **Risks and decisions.** Choose the minimum supported experience and define
  which excluded components users can add later. Hidden dependency coupling
  can increase footprint or remove recovery behavior.
- **Verification.** Install, boot, update and recover from the supported
  minimal selection. Compare disk and memory use with Balanced and verify
  installation of a supported optional component. [Phase 03](phases/03-installable-system.md)

### PROFILE-005 · Custom

Allow users to define, validate, export and reuse their own configurations.
Evaluate which installer choices, settings and components the manifest may express.

- **Dependencies and candidate scope.** Phase 06 schemas and import policy.
  Evaluate Phase 10 integration for custom installation images. Gaming,
  Development, Battery and Workstation remain earlier template candidates
  subject to workload and maintenance evidence.
- **Risks and decisions.** Determine whether custom definitions can inherit from
  presets, how they express unsupported components, and how sharing handles
  secrets and provenance. Conflicting keys and incompatible machines constrain
  portability.
- **Verification.** Round-trip and preview a custom profile and test supported
  and incompatible imports, actionable conflicts and redaction.
  [Composer](FEATURES.md#composer) · [IDEA-003](IDEAS.md#idea-003--system-dna)

## Shared architecture under evaluation

- Use one distribution, package ecosystem, signing and update policy, installer
  and support baseline. Model profile differences as versioned inputs to a
  common base. Reuse modules with declared dependencies and conflicts.
- Evaluate making compatible presets selectable and customizable during
  installation. The installed system should be able to report the selected
  profile version, effective settings and local overrides. Use existing package,
  settings and deployment backends for changes in their ownership domains.
- Evaluate versioned schemas with compatibility constraints, reviewable
  defaults and validation errors that identify the source of each conflict.
  Decide how explicit overrides, presets and site or hardware defaults interact.
  Ensure preview and apply agree on which settings are owned and keep user data
  and mutable service state outside the declarative profile by default.
- Design exports around explicit field coverage, portability and redaction.
  Verify provenance and signatures where required for packages or privileged
  actions. Product guarantees depend on coherent failure handling and recovery
  across the owning backends. [ADR-005](decisions/0005-package-ecosystem.md) ·
  [ADR-006](decisions/0006-filesystem.md) · [ADR-009](decisions/0009-privileges.md)

## Dynamic Profile Switching

[IDEA-011](IDEAS.md#idea-011--dynamic-profile-switching) records the approval
and candidate phases. Evaluate switching the active profile, combining compatible
definitions, exporting a portable definition, cloning it independently,
branching it while retaining ancestry, and restoring a previous supported state.

- **Operation classes.** Evaluate settings-only transactions first. Package or
  service changes may require ordered backend actions and restart. Changes to
  kernel, drivers, boot or ABI may require an alternate deployment, reboot or
  explicit refusal. Profile history and bootable variant history have different
  state boundaries. [System Branching](FEATURES.md#system-branching)
- **Decisions.** Define deterministic composition and conflict rules, stable
  identity and lineage, required authorization, plan freshness, and which state
  each operation can reverse. Model partial failure and recovery across packages,
  services and settings before supporting cross-backend switching.
- **Evidence gate.** In disposable VMs, test compatible selection,
  composition conflicts, clone independence, branch ancestry and secret-free
  export. Compare effective state with the preview. Exercise interrupted
  transitions, incompatible imports, restoration and user data preservation.
  Record operations that require restart, reboot, staged deployment or refusal.
  [Phase 06](phases/06-user-control.md) · [Phase 08](phases/08-system-branching.md)
