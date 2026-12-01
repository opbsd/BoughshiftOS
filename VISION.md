# BoughshiftOS vision

**Your system. Your rules.**\
*An independent Linux distribution built for maximum user control, unrestricted
customization, transparency, modularity and reversible experimentation.*

BoughshiftOS aims to serve general desktop use, development, gaming, and
people who want to inspect or customize the operating system itself. Users
should be able to understand, modify, remove, and replace components within
documented technical limits. Defaults should be useful and adjustable. Local
operation and optional network services should remain available without
mandatory accounts, telemetry, commercial services, or a particular desktop.

## Principles

1. **User sovereignty.** The owner decides the policies that govern the machine.
2. **Maximum customization.** Make supported choices inspectable and editable.
3. **System modularity.** Define interfaces so components can be replaced.
4. **Transparency.** Expose changes, provenance, dependencies, and constraints.
5. **Reversibility.** Preview and restore supported operations with clear limits.
6. **Software independence.** Own the build infrastructure, configuration,
   package repository, update policy, and release process.
7. **User choice.** Ship sensible defaults with supported alternatives.
8. **Data integrity.** Protect existing state and make failures recoverable.
9. **Security without unnecessary restrictions.** Default to least privilege and
   explain decisions and their effects.
10. **Performance and efficiency.** Measure cost and performance before tuning.
11. **Privacy by default.** Keep data local by default and make exports voluntary.
12. **Long-term maintainability.** Reuse established upstream components when
    they meet the requirements and document when custom components are justified.

## Boundaries

BoughshiftOS will own its distribution layer. Arch, Debian, Ubuntu, Fedora,
Alpine, Gentoo, and Linux From Scratch are outside that base. Contributors may
use an existing Linux distribution as a build host. Mature upstream projects
such as Linux, musl, glibc, Wayland, Qt, and KDE are valid building blocks.

[Integration Trials](docs/FEATURES.md#integration-trials) demonstrate one form
of reversible experimentation in project folders. Distribution foundations
enable everyday computing and future system-level tools. Users should be able
to opt out of those tools without losing the general-purpose system.

## Product direction

Develop and qualify the main general-purpose system first. Balanced is the
primary configuration and the reference for a shared base. Evaluate additional
installer-selectable, user-customizable configurations through declarative
profiles and modular components on that base. See the [profile direction](docs/PROFILES.md).

Keep RootWeave as a proposed future name pending a separate owner decision.
Use BoughshiftOS as the current project name. [Naming proposal](docs/IDEAS.md#idea-015--rootweave-name)

See [STATUS.md](STATUS.md) for verified progress, the [roadmap](ROADMAP.md)
for delivery commitments, and the [idea catalog](docs/IDEAS.md) for proposed
extensions.
