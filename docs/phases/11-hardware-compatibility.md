# Phase 11 · Hardware, Compatibility and Performance

**Status** · TODO\
**Scope** · Establish evidence for compatibility and efficiency on real systems.\
**Prerequisites** · Installed core and desktop from P03/P04 for full coverage.
Use approved test machines and disposable VM disks.\
**Deliverables** · Hardware and application matrix, benchmarks, regression
fixtures and documented unsupported combinations.

## Milestone P11-M01 · Hardware and applications

- **P11-T01 — TODO.** Verify supported UEFI boot and recovery, networking,
  Bluetooth, audio, suspend and power on representative x86-64 systems.
- **P11-T02 — TODO.** Test Intel, AMD and NVIDIA graphics on declared models
  and drivers. Check rendering, Wayland and shader/Vulkan support.
- **P11-T03 — TODO.** Test browser, development tools, Steam/Proton and a
  representative set of applications, including multilib where selected in
  ADR-002. Record version and driver details.
- **P11-T04 — TODO.** Establish baseline boot, memory, power and application
  measurements. Preserve reproducible workload and regression criteria.
  Depends on P11-T01 through P11-T03 for the claimed matrix.

## Risks and exit gate

Hardware and application compatibility depend on versions and policy. Exit
with repeatable measurements and passing cases for the published support
matrix. Keep untested combinations labeled as such.
