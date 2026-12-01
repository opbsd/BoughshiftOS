# Idea catalog

This catalog records intent, open questions and evidence needed for future
decisions. Use [FEATURES.md](FEATURES.md) for existing and planned capability
specifications, [PROFILES.md](PROFILES.md) for profile requirements, and the
[roadmap](../ROADMAP.md) and its phase files for delivery scope and task states.
[STATUS.md](../STATUS.md) links the current work and verified evidence.

Idea IDs are permanent even if names change. Prior backlog names appear beside
the successor entries. **Approval** describes the scope decision. **Planned**
refers to an existing roadmap feature, and **Proposed** requires a decision
before work can be scheduled. **Implementation** uses the project task states
when applicable. TODO here means the described scope has no implementation
evidence. Candidate phases are places to evaluate fit after prerequisites pass.
To promote an idea, record the owner's scope decision and rationale, reference
the idea ID in the owning feature and phase, and use an ADR for architectural
choices. Evaluate prior art, reuse, feasibility, operational cost and verification
before making novelty or support claims.

## IDEA-001 · System Branching

- **Intent.** Risky updates are hard to evaluate on an everyday system.
  Stage a bootable variant, compare changes and promote or discard it.
  Isolation gives users a chance to evaluate changes before adoption.
- **Approval and implementation.** Planned in Phase 08. Implementation · TODO.
  The implemented project-folder [Integration Trials](FEATURES.md#integration-trials)
  supply a workflow precedent with a different state and privilege boundary.
- **Dependencies and limits.** Native package transactions, persistent storage,
  boot entries and managed history. Shared service migrations, ABI and disk usage
  can limit rollback.
- **Decisions and verification.** Choose deployment, state-sharing and promotion
  contracts. Follow the VM tests for failed boot, rollback, migration compatibility,
  and preserved user data. [Feature](FEATURES.md#system-branching) ·
  [Phase 08](phases/08-system-branching.md) · [ADR-006](decisions/0006-filesystem.md)

## IDEA-002 · Live System Composer

- **Intent.** Users need to understand and control the component mix in a custom
  system. Compose modular choices in a validated manifest and preview their
  dependencies and conflicts before building or applying a supported plan.
- **Approval and implementation.** The custom-image [Composer](FEATURES.md#composer)
  is Planned in Phase 10 and TODO. Interactive planning and any live application
  to an installed system are Proposed and TODO. Evaluate them after the image
  contract is proven, with Phase 06 and 08 backends where applicable.
- **Dependencies and limits.** Native recipes, signatures, installer and profile
  schemas. Unsupported mixes, out-of-date plans and required reboots may limit
  which changes can run in place.
- **Decisions and verification.** Define what “live” means, component boundaries
  and which backend may apply a change. Compare the preview with a clean install,
  then test refusals or safe recovery for any approved in-place change.
  [Phase 10](phases/10-composer.md) · [Profiles](PROFILES.md)

## IDEA-003 · System DNA

- **Intent.** A list of installed packages omits settings and build inputs users
  need to reproduce a known configuration. Export a versioned declaration with
  references to packages, provenance, profiles and supported settings so a user
  can inspect, compare and reconstruct the declared scope.
- **Approval and implementation.** Proposed · TODO. Evaluate in Phase 10 after
  the Phase 02 metadata and Phase 06 profile contracts. Absorbs the former
  **Configuration Portability** backlog item for selected settings, which remains
  covered by the planned settings profile scope where applicable.
- **Dependencies and limits.** Composer manifests, settings serialization, native
  package records and redaction. Secrets, user data, mutable service state and
  unavailable artifacts require separate handling.
- **Decisions and verification.** Decide whether a composed declaration can refer
  to existing schemas, what it covers and how older versions migrate. Round-trip a
  representative configuration into a clean VM, compare declared state and report
  unsupported fields and missing inputs. Test secret exclusion.
  [Composer](FEATURES.md#composer) · [Profiles](PROFILES.md) · [IDEA-007](#idea-007--self-rebuilding-os)

## IDEA-004 · Weave Time

- **Intent.** Users need a comprehensible history after packages, services or
  settings change. Show managed changes and their outcomes with linked recovery
  where the owning backend supports it.
- **Approval and implementation.** Planned as [Timeline](FEATURES.md#timeline)
  in Phase 07 · TODO. Weave Time is a proposed name. The existing Timeline
  owns the event model and planned scope.
- **Dependencies and limits.** Transaction IDs, producer coverage, retention and
  redaction. Missing events and unmanaged changes limit the history.
- **Decisions and verification.** Set event, ordering and retention contracts.
  Correlate a package event and settings event with their transaction records,
  and exercise failure, restart and supported reversal.
  [Phase 07](phases/07-system-timeline.md) · [IDEA-010](#idea-010--causal-recovery)

## IDEA-005 · Absolute Transparency

- **Intent.** Processes, services, dependencies and system activity can be hard
  to explain across separate tools. Connect supported observations to provenance,
  dependencies and recorded changes so users can understand what the system is
  doing and where the evidence comes from. Includes the former **System Explain**
  backlog item's provenance and dependency view.
- **Approval and implementation.** Proposed · TODO for the combined view.
  Evaluate in Phase 09 after Phase 02 metadata and Phase 07 history. The name
  expresses an aim. Coverage would be limited to documented observable sources.
- **Dependencies and limits.** Inspector, Timeline and trusted package/service
  metadata. Permissions, missing records, overhead and privacy limit observation.
- **Decisions and verification.** Define supported sources, visibility, retention
  and how uncertainty appears. Trace a process or service to known ownership and
  a managed change, then verify labels for missing, denied or stale evidence.
  [Inspector](FEATURES.md#inspector) · [Timeline](FEATURES.md#timeline) ·
  [Package Ecosystem](FEATURES.md#package-ecosystem)

## IDEA-006 · Application Sovereignty

- **Intent.** Users often lack a clear way to review or restrict application
  behavior. Show supported access policies and allow granular, reversible
  changes through authorized backends. Includes the former **Permission Studio**
  review and editing workflow.
- **Approval and implementation.** Proposed · TODO. Phase 09 plans policy
  evaluation. Any shipped enforcement, app policy scope and UI require their
  own evidence and approval. Evaluate a Control Center module where appropriate.
- **Dependencies and limits.** ADR-009 authorization, process and app identity,
  and evaluated Linux enforcement mechanisms. Policy may vary by app format and
  kernel support. Restriction can break apps or suggest coverage beyond the backend.
- **Decisions and verification.** Choose supported app identities, resources,
  policy lifecycle, default behavior and failure handling. Independently test
  allowed and denied access, app compatibility, rollback and performance for an
  explicitly supported policy. [Phase 09](phases/09-inspector-security.md) ·
  [ADR-009](decisions/0009-privileges.md) · [Control Center](FEATURES.md#control-center)

## IDEA-007 · Self-Rebuilding OS

- **Intent.** A declaration has limited recovery value without a way to restore
  it. Rebuild the declared system from verified inputs and check the result,
  including a recovery exercise from a blank target.
- **Approval and implementation.** Proposed · TODO. Phase 10 is a candidate
  for a reconstruction experiment after Composer. Phase 12 could qualify
  recovery guarantees if the experiment succeeds.
- **Dependencies and limits.** System DNA, bootstrap/toolchain, retained recipes
  or artifacts, trust roots, installer and compatible hardware. Expired metadata,
  missing inputs, and nondeterminism may prevent a rebuild or byte-level parity.
- **Decisions and verification.** Define supported inputs, offline retention and
  expected equivalence. Distinguish matching declared state from matching
  artifact hashes. Reconstruct in a clean VM, compare the chosen evidence and
  fail clearly when an input is missing or fails verification.
  [IDEA-003](#idea-003--system-dna) · [Phase 10](phases/10-composer.md) ·
  [Phase 12](phases/12-release-readiness.md) · [ADR-003](decisions/0003-toolchain.md)

## IDEA-008 · Adaptive Hardware Profiles

- **Intent.** One set of defaults can fit machines poorly. Use reviewable hardware
  observations and tested rules to suggest compatible settings, preserving the
  user's policy and the ability to decline or reverse the selection.
- **Approval and implementation.** Proposed · TODO. Evaluate with the Phase 11
  matrix and informed by Phase 06 settings support.
- **Dependencies and limits.** Supported probes, profile schema, known driver and
  firmware compatibility and repeatable benchmarks. Hotplug, misclassification
  and fragile tuning can degrade or interrupt a session.
- **Decisions and verification.** Choose probe scope, consent, recommendation
  versus automatic application, and response to hardware changes. Verify known
  and unknown machines, safe fallback and measured impact against Balanced.
  [Phase 11](phases/11-hardware-compatibility.md) · [Profiles](PROFILES.md)

## IDEA-009 · System Surgery

- **Intent.** Direct edits to system components have broad failure modes.
  Rehearse a supported privileged change in a controlled environment and provide
  a reviewed path back. Includes the former **Configuration Lab** intent of
  reversible settings experiments and deployment previews.
- **Approval and implementation.** Proposed · TODO as a broader workflow.
  Evaluate after Phase 06 plans and Phase 08 deployment recovery. Reuse those
  features for supported operations and select a candidate phase only for the gaps.
- **Dependencies and limits.** Shared transaction backends, recovery layout and
  boot access. Firmware, external side effects and incompatible data migrations
  may be outside the recoverable scope.
- **Decisions and verification.** Choose supported components and define which
  operations may be previewed, applied or refused. Induce failure in a disposable
  deployment, verify recovery with seeded user data and check that unsupported
  operations are refused before mutation. [Control Center](FEATURES.md#control-center) ·
  [System Branching](FEATURES.md#system-branching)

## IDEA-010 · Causal Recovery

- **Intent.** When a regression follows several changes, an event list leaves the
  user to infer what happened. Rank plausible contributors using transaction and
  diagnostic evidence, show the uncertainty, and link to supported recovery.
- **Approval and implementation.** Proposed · TODO. Evaluate after Phase 07
  history and recovery, with Phase 09 evidence and Phase 08 deployment context
  where available.
- **Dependencies and limits.** Stable correlation identifiers, comparable state
  and local diagnostic data. Missing events or concurrent changes can make
  temporal correlation misleading.
- **Decisions and verification.** Set evidence thresholds and authorization for
  recovery. Test seeded regressions, unrelated concurrent changes and missing
  history. Show ambiguity and verify user-approved reversal through the owning
  backend. [Timeline](FEATURES.md#timeline) · [Phase 07](phases/07-system-timeline.md) ·
  [IDEA-005](#idea-005--absolute-transparency)

## IDEA-011 · Dynamic Profile Switching

- **Intent.** Changing configuration intent after install can require manual
  edits with unclear effects. Explore switching, combining, exporting, cloning,
  branching and restoring profiles with a reviewable diff and recovery boundary.
- **Approval and implementation.** Proposed · TODO for the expanded workflow.
  Phase 06 already plans export and supported settings rollback. Evaluate the
  wider scope after those contracts, with Phase 08 for bootable variants when
  necessary.
- **Dependencies and limits.** Versioned profiles, settings ownership and signed
  package transactions. Conflicts, incompatible ABIs, data migrations and
  reboot requirements can limit composition and switching.
- **Decisions and verification.** Define precedence, identity, transactional
  boundaries and supported operation classes. Follow the
  [feasibility and verification criteria](PROFILES.md#dynamic-profile-switching).

## IDEA-012 · System Inspector

- **Intent.** Users need a local view of running processes, resources and
  connections and a way to understand visibility limits.
- **Approval and implementation.** Planned as [Inspector](FEATURES.md#inspector)
  in Phase 09 · TODO. System Inspector is a proposed display name for that
  capability. Wider transparency and app enforcement have separate scope decisions.
- **Dependencies and limits.** Linux observation interfaces, user boundaries and
  opt-in retention. Process races and privilege limits affect what can be shown.
- **Decisions and verification.** Choose sources, scope and optional collection
  rules. Compare shown process and connection facts with the test fixtures and
  check exit races, denied access, retention and overhead.
  [Phase 09](phases/09-inspector-security.md) · [IDEA-005](#idea-005--absolute-transparency)

## IDEA-013 · Control Center

- **Intent.** Advanced settings are scattered across files and tools. Provide
  consistent plans, previews and recovery through GUI, CLI and text on shared
  backends so users can apply supported changes deliberately.
- **Approval and implementation.** Planned in Phase 06 · TODO. The existing
  [Control Center specification](FEATURES.md#control-center) owns its requirements.
- **Dependencies and limits.** Installed system, shared backend contracts, native
  desktop for the GUI and scoped authorization. External writes can stale a plan.
- **Decisions and verification.** Select the first setting and authorization
  mechanism. Verify equivalent plans from independent clients, stale and denied
  operations, and reversal of one supported setting.
  [Phase 06](phases/06-user-control.md) · [ADR-009](decisions/0009-privileges.md)

## IDEA-014 · Automation Engine

- **Intent.** Users may want recurring local actions in response to known events.
  Preserve the former backlog proposal for user-defined rules with scoped
  authority and explainable outcomes.
- **Approval and implementation.** Proposed · TODO. No assigned phase.
- **Dependencies and limits.** Evaluate existing schedulers and event tools,
  backend authorization and event contracts. Loops, replay and excessive
  permissions can amplify mistakes.
- **Decisions and verification.** Identify a workflow with a documented gap,
  decide reuse and permission model, and test a bounded rule for denied actions,
  duplicates, restarts and useful diagnostics. [Phase 07](phases/07-system-timeline.md) ·
  [ADR-009](decisions/0009-privileges.md)

## IDEA-015 · RootWeave name

- **Intent.** Preserve RootWeave as a possible name for the independent
  distribution. Provide a durable reference for a later naming decision.
- **Approval and implementation.** Proposed · TODO. No assigned phase.
  BoughshiftOS is the current name.
- **Dependencies and limits.** Owner decision, name and availability checks, and
  an inventory of public identifiers and user data migration implications.
- **Decisions and verification.** Decide whether to adopt the proposed name and
  which identifiers, if any, would migrate. Before an authorized change, verify
  the identifier inventory and migration and compatibility plan.
  [Vision](../VISION.md#product-direction) · [ADR-001](decisions/0001-independence.md)
