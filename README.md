# gkilinux

AOSP / Android Generic Kernel Image (GKI) family adapter for the Shared Overlay Engine.

## Current status

**Inventory pending.** This repository establishes the GKI-family base contract and validator, but it does not yet claim support for any downstream AOSP build. The overlay manifest intentionally contains no fabricated device/build entries. The base source is recorded as a candidate upstream location but remains unpinned until the source inventory and revision review are completed.

Nine candidate source/tooling repositories have been inventoried in [sources/candidates.json](sources/candidates.json). These are composition candidates, not nine downstream overlays. Their observed commit IDs are discovery evidence only—not approved immutable pins. In particular, the Android Common Kernel fork's default branch is named `droidian`; the driver-template and build-action repositories need independent toolchain/license validation; the AOSP builder README advertises ARM64 only; the LXC/Docker patch candidate advertises Android 12 / 5.10 only; and the legacy `kernel_build@gale` candidate is not assumed GKI-compatible. Two candidate repositories had no README available during discovery, and `agb` documentation is incomplete.

## Source candidate qualification

A bounded read-only review of the nine candidate repositories is recorded in [docs/source-candidate-qualification.md](docs/source-candidate-qualification.md). It distinguishes README claims from verified build evidence, records missing or unresolved license/provenance information, and keeps all candidates unapproved. No source pins or downstream overlays are promoted by that review.

## Architecture

- **GKI base:** common orchestration, source provenance, patch ordering, configuration validation, provider-neutral evidence, and adapter lifecycle.
- **Candidate source components:** reviewed independently for provenance, immutable revision, license, branch intent, build reproducibility, and compatibility before they are imported or invoked.
- **Downstream overlays:** one isolated overlay per verified AOSP downstream build, each with its own source pins, defconfig, toolchain, ABI/KMI declaration, vendor modules, device tree, boot artifacts, signing/AVB inputs, license review, and test evidence.
- **Artifact isolation:** no implicit sharing of vendor modules, boot/vendor_boot/init_boot images, DTBO, AVB keys, proprietary components, or device-specific configuration.
- **Fail closed:** unknown capabilities, unpinned sources, uncertain licensing, and missing target validation never become support claims.

## Validation

```sh
python3 overlay_engine/validate.py overlays/manifest.json
python3 -m json.tool sources/candidates.json > /dev/null
python3 -m unittest discover -s tests -p 'test_overlay_manifest.py' -v
```

CI runs the same validator, JSON check, and unit tests. A passing contract test validates metadata rules only; it does not build or boot a kernel or Android image.

## Next steps

1. Qualify the nine candidate source components and confirm the correct GKI baseline/branch.
2. Inventory the intended downstream AOSP builds and their authoritative source repositories.
3. Pin GKI and each downstream source to reviewed immutable commits/tags.
4. Add one isolated manifest entry per verified downstream build.
5. Add target-specific build/test adapters and evidence before changing any overlay from `planned` to a validated support state.
