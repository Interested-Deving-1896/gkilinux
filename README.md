# gkilinux

AOSP / Android Generic Kernel Image (GKI) family adapter for the Shared Overlay Engine.

## Current status

**Inventory pending.** This repository establishes the GKI-family base contract, machine-readable schemas, and fail-closed offline validator, but it does not yet claim support for any downstream AOSP build. The overlay manifest intentionally contains no fabricated device/build entries. The base source is recorded as a candidate upstream location but remains unpinned until the source inventory and revision review are completed.

Nine candidate source/tooling repositories have been inventoried in [sources/candidates.json](sources/candidates.json). These are composition candidates, not nine downstream overlays. Their observed commit IDs are discovery evidence only—not approved immutable pins. Every record remains `unqualified`; the inventory explicitly tracks provenance, license, branch-intent, compatibility, and reproducibility gates. `partial` evidence means only that the existing inventory contains a limited descriptive clue, not that a gate passed. No candidate has been promoted or imported. In particular, the Android Common Kernel fork's default branch is named `droidian`; the driver-template and build-action repositories need independent toolchain/license validation; the AOSP builder README advertises ARM64 only; the LXC/Docker patch candidate advertises Android 12 / 5.10 only; and the legacy `kernel_build@gale` candidate is not assumed GKI-compatible. Two candidate repositories had no README available during discovery, and `agb` documentation is incomplete.

## Architecture

- **GKI base:** common orchestration, source provenance, patch ordering, configuration validation, provider-neutral evidence, and adapter lifecycle.
- **Candidate source components:** reviewed independently for provenance, immutable revision, license, branch intent, build reproducibility, and compatibility before they are imported or invoked.
- **Downstream overlays:** one isolated overlay per verified AOSP downstream build, each with its own source pins, defconfig, toolchain, ABI/KMI declaration, vendor modules, device tree, boot artifacts, signing/AVB inputs, license review, and test evidence.
- **Artifact isolation:** no implicit sharing of vendor modules, boot/vendor_boot/init_boot images, DTBO, AVB keys, proprietary components, or device-specific configuration.
- **Fail closed:** unknown capabilities, unpinned sources, uncertain licensing, and missing target validation never become support claims.

## Validation and schemas

The normative JSON Schemas are `schemas/overlay-manifest.schema.json` and `schemas/source-candidates.schema.json`. The standard-library validator independently enforces critical invariants at runtime, including full immutable commit-ID syntax, nested object/list types, candidate-only status, and all five qualification gates.

```sh
python3 overlay_engine/validate.py overlays/manifest.json --candidates sources/candidates.json
python3 -m json.tool schemas/overlay-manifest.schema.json > /dev/null
python3 -m json.tool schemas/source-candidates.schema.json > /dev/null
python3 -m unittest discover -s tests -p 'test_overlay_manifest.py' -v
```

CI runs the same validator, schema JSON syntax checks, and unit tests. A passing contract test validates metadata rules only; it does not build or boot a kernel or Android image.

## Next steps

1. Complete the five evidence gates for each candidate; current records remain unqualified and their observed commits are not accepted pins. Confirm the correct GKI baseline/branch.
2. Inventory the intended downstream AOSP builds and their authoritative source repositories.
3. Pin GKI and each downstream source to reviewed immutable commits/tags.
4. Add one isolated manifest entry per verified downstream build.
5. Add target-specific build/test adapters and evidence before changing any overlay from `planned` to a validated support state.
