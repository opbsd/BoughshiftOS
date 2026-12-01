# Phase 04 · Desktop Foundation

**Status** · TODO\
**Scope** · Ship a usable Wayland session on the independent system.\
**Prerequisites** · P01-T06 ABI evidence for runtime work and P02/P03 package
and install contracts for the full gate. The host app remains a test client.\
**Deliverables** · Source-built graphics, input, fonts, compositor/session,
dynamic Python/Qt, desktop app, file manager, terminal, browser, network and
audio, with a record of what is supported.

## Milestone P04-M01 · Native runtime

- **P04-T01 — TODO.** Record the dependency graph for dynamic CPython, Qt,
  Wayland, Mesa/graphics drivers, input and fonts. Verify a software-rendered
  compositor and Qt client in the independent VM. Depends on P01-T06.
- **P04-T02 — TODO.** Evaluate KDE Plasma, alternate sessions and PipeWire.
  Verify a login session with keyboard, mouse, terminal, file manager, network,
  audio and browser on the test guest. Depends on P04-T01.
- **P04-T03 — TODO.** Package the workspace app with its launcher and opening
  behavior. Run Field Notes on the installed guest with keyboard and mouse,
  light and dark themes, narrow layout and supported fractional scaling.
  Depends on P04-T02 and the Phase 03 gate.

## Risks and exit gate

Track Qt/Python ABI compatibility and the difference between software rendering
and accelerated hardware. Exit when the independent installed system runs a
usable graphical session and Field Notes, including selective Apply and Undo.
