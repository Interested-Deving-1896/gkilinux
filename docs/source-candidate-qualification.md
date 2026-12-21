# GKI candidate source qualification notes

This document records a bounded, read-only review of candidate repository documentation on the branches recorded in `sources/candidates.json`. It is discovery evidence, not approval to import code, invoke workflows, publish artifacts, or create downstream overlays.

## Review rules

A candidate becomes eligible for a later technical review only after its origin and immutable revision are verified, its complete license/provenance chain is reviewed, its actual implementation and dependencies are inspected, and its target compatibility is demonstrated. A README claim is not a build result. A repository-level license file does not automatically settle licenses of bundled patches, binaries, submodules, or inherited source.

## Findings

| Candidate | Observed documentation | Qualification outcome |
|---|---|---|
| `android-common-gki-base` | The recorded fork branch is `droidian`. Its README contains Android Common Kernel contribution guidance, including arm/arm64/x86/x86_64 GKI configuration/build expectations for accepted patches. | **Not a canonical base pin.** The branch name and fork ancestry must be reconciled with the authoritative Android Common Kernel branch/revision before use. A root `LICENSE` file was not found at the checked path; inspect inherited kernel licensing and notices. |
| `gki-driver-template` | README describes an ARMv8.3 Android GKI driver template, rooted-device testing, Android 12 / 5.10 kit, and a Win11 + WSL2 + llvm-msvc development setup. Root license is MIT. | **Narrow tooling candidate only.** Do not generalize to other architectures, Android releases, or GKI branches. Review the complete source, external kit, signing path, and rooted-device assumptions before adoption. |
| `android-kernel-build-action` | README claims aarch64 and x86_64 and lists Android 12–16 kernel branches (5.10 through 6.12). Root license is GPL-3.0-or-later. | **Potential reusable CI component, not validated.** Claims are README-only. Inspect action implementation, downloaded toolchains, artifact handling, pinning, permissions, and per-branch reproducibility before wiring it into release builds. |
| `aosp-gki-builder` | README labels its build status ARM64-only and lists Android Common Kernel/GKI branch build workflows. | **ARM64-only candidate.** Do not infer x86_64 support. The checked repository root did not expose a `LICENSE` file; establish upstream origin and inherited licensing before reuse. |
| `kernelsunext-susfs` | README fetch on the recorded `master` branch returned not found. | **Unqualified.** Confirm repository visibility, branch, source identity, contents, license, and exact revision; do not infer functionality from its name. |
| `gki-custom-lxc-docker` | README describes LXC/Docker-related GKI configuration and explicitly limits itself to Android 12 / 5.10. | **Narrow patch candidate only.** Keep isolated to the stated branch until independently ported and tested. The checked root `LICENSE` path was not available; resolve source and patch licensing first. |
| `legacy-kernel-build` | README and root license fetch on the recorded `gale` branch returned not found. | **Unqualified legacy candidate.** Do not treat it as GKI-compatible. Confirm branch existence, ancestry, content, and licensing before any use. |
| `kernelsu-susfs` | README describes a combined repository covering GKI, Sultan, and OnePlus kernel families, with KernelSU and SUSFS integrations. A root `LICENSE` file was not found at the checked path. | **Mixed-family candidate, not an overlay.** Split and inspect the GKI-specific source lineage and patch set; do not import Sultan/OnePlus content into GKI by association. Resolve licensing and upstream ownership. |
| `android-gki-builder-agb` | README still contains pending description and architecture sections; it declares GPL-3.0 in its license section and points to a root license file. | **Insufficiently documented.** Inspect source, workflows, dependencies, and origins before assigning a build role. |

## Baseline and target identity

The manifest continues to name `https://android.googlesource.com/kernel/common` as the intended GKI base location, but its revision remains null and `pin_status` remains `unresolved`. This is deliberate: no immutable base revision is selected by this documentation review.

The nine entries above are composition/tooling candidates, not nine downstream AOSP device overlays. No downstream overlay is added. A real overlay still requires an authoritative downstream repository and immutable revision plus its own defconfig, toolchain, ABI/KMI declaration, vendor-module provenance, device-tree and boot artifact identity, license review, isolated artifact namespace, and target-specific build/boot evidence.

## Next qualification gates

1. Verify each fork's upstream parent, exact default branch, commit ancestry, and recorded commit.
2. Inspect all source files, submodules, patch payloads, workflow actions, and downloaded binary/toolchain inputs.
3. Resolve complete licensing and notice obligations, including inherited kernel and third-party components.
4. Reproduce builds in isolated, least-privilege CI with immutable action/toolchain/source pins.
5. Identify intended downstream AOSP builds from authoritative project repositories; only then add per-target overlays.
6. Keep all support and validation states unchanged until reproducible evidence exists.

No workflow was dispatched, no build was run, and no source was imported or promoted during this review.
