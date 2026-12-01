# Phase 09 · Inspector and Security

**Status** · TODO\
**Scope** · Offer optional system observation and evaluate enforcement.\
**Prerequisites** · P03 users and boot, ADR-009 authorization, and relevant P07
event contracts for audit linkage. Threat modeling can begin earlier.\
**Deliverables** · Threat model, privilege and retention policy, inspector
prototype and independently testable enforcement decisions.

## Milestone P09-M01 · Observe and evaluate policy

- **P09-T01 — TODO.** Document privilege boundaries, threat model, supported
  data and opt-in retention. Define review scenarios.
- **P09-T02 — TODO.** Prototype process, resource and connection views using
  bounded Linux interfaces. Test visibility across users and failure states.
  Depends on P09-T01.
- **P09-T03 — TODO.** Evaluate optional audit/eBPF, namespaces, cgroups and
  LSM policy. Test authorized and denied operations and runtime overhead
  independently from observation. Depends on P09-T01.

## Risks and exit gate

Avoid pervasive monitoring and broad privileged collection. Exit with verified
opt-in observations and explicit evidence and scope for every shipped policy.
