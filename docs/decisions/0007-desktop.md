# ADR-007 · Desktop stack

**Status** · Proposed.

## Context

The existing Qt Widgets app runs on Linux, and the historical Arch image
exercised Plasma. The independent image is a serial environment.

## Decision

Plan for Wayland. Evaluate KDE Plasma and PipeWire as initial desktop and
audio choices, with source-built dynamic CPython, Qt and native graphics
dependencies. Preserve the ability to select alternate sessions.

## Alternatives

Start with a small compositor before evaluating Plasma, evaluate a different
full desktop, or defer a complete session during runtime bring-up.

## Rationale

Upstream components provide accessibility, settings and hardware integration.
A small compositor is enough to isolate early dependency and rendering issues.

## Consequences

The ABI, graphics drivers, input, portals, session startup, Qt plugin
packaging and audio services need qualification in the independent guest.

## Validation

Boot a native VM compositor, launch the app and then verify the installed
session. Check file opening, keyboard/mouse, themes, scaling, audio, network
and alternate session selection.

The [headless Qt trial](../checkpoints/2026-12-03-qt-wayland.md) exercises
the software raster path with a Qt probe and Weston in the native guest.
Phase 04 covers the Workspace application, input and an installed session.

## Related tasks

[Phase 04](../phases/04-desktop-foundation.md) P04-T01 through P04-T03.
