# Phase 10 · Boughshift Composer

**Status** · TODO\
**Scope** · Generate custom installable images through the official build flow.\
**Prerequisites** · P02 recipes and signatures, P03 installer, and P06 profiles
for importing managed configuration.\
**Deliverables** · Versioned manifest, validation, build provenance and VM
verification.

## Milestone P10-M01 · Declarative images

- **P10-T01 — TODO.** Define a manifest for kernel, package, desktop, service,
  driver, application, profile and theme choices. Validate conflicting values
  and versioned imports.
- **P10-T02 — TODO.** Generate an image through the official pipeline.
  Verify build records, source graph, secret exclusion and signature scope.
  Depends on P10-T01.
- **P10-T03 — TODO.** Install a generated image in a clean VM and compare
  package/service state against the manifest. Verify unsupported combinations
  produce actionable errors. Depends on P10-T02.

## Risks and exit gate

User manifests can introduce unsupported variants or sensitive configuration.
Exit with a repeatable, auditable image build and an install that matches the
validated manifest.
