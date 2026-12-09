# gkilinux

AOSP / Android Generic Kernel Image (GKI) family adapter for the Shared Overlay Engine.

## Current status

**Inventory pending.** This repository establishes the GKI-family base contract and validator, but it does not yet identify or claim support for any downstream AOSP build. The overlay manifest intentionally contains no fabricated device/build entries. The base source is recorded as a candidate upstream location but remains unpinned until the source inventory and revision review are completed.

## Architecture

- **GKI base:** common orchestration, source provenance, patch ordering, configuration validation, provider-neutral evidence, and adapter lifecycle.
- **Downstream overlays:** one isolated overlay per verified AOSP downstream build, each with its own source pins, defconfig, toolchain, ABI/KMI declaration, vendor modules, device tree, boot artifacts, signing/AVB inputs, license review, and test evidence.
- **Artifact isolation:** no implicit sharing of vendor modules, boot/vendor_boot/init_boot images, DTBO, AVB keys, proprietary components, or device-specific configuration.
- **Fail closed:** unknown capabilities, unpinned sources, uncertain licensing, and missing target validation never become support claims.

## Validation

```sh
python3 overlay_engine/validate.py overlays/manifest.json
python3 -m unittest discover -s tests -p 'test_overlay_manifest.py' -v
```

CI runs the same validator and unit tests. A passing contract test validates metadata rules only; it does not build or boot a kernel or Android image.

## Next steps

1. Inventory the intended downstream AOSP builds and their authoritative source repositories.
2. Pin GKI and each downstream source to immutable commits/tags.
3. Add one isolated manifest entry per verified downstream build.
4. Add target-specific build/test adapters and evidence before changing any overlay from `planned` to a validated support state.
