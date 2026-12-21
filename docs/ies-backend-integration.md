# IES backend integration — GKILinux

## Decision
GKILinux consumes the Incus Engine Subsystem (IES) through a family-owned adapter. IES/AIE provides common Incus-facing image/test/runtime contracts; GKILinux retains ownership of GKI source pins, kernel build recipes, defconfigs, toolchains, ABI/KMI, vendor modules, device trees, boot artifacts, AVB/signing, device compatibility and provenance.

The shared architecture is proposed in [IES PR #26](https://github.com/Interested-Deving-1896/Incus-Engine-Subsystem/pull/26). IES Runtime v1, the experimental read-only provider and AIE image/test contract remain draft/unmerged. This document is a consumer boundary, not an executable backend.

## Distinct target classes
- **GKI kernel build:** use the IES Linux toolkit only as a declared Linux build/test execution component. Kernel compilation remains in the GKILinux build backend with exact source revision, toolchain, defconfig and ABI/KMI evidence. An Incus Linux guest is not automatically a GKI boot target.
- **Android userspace:** the IES Waydroid toolkit may be considered for a separately declared Android userspace workload when its exact capabilities are present. This does not boot or validate the GKI kernel on a device.
- **Downstream device/AOSP overlays:** each overlay requires its own immutable source identity, vendor/device configuration, ABI/KMI and artifact isolation. The currently empty overlay inventory stays empty until verified downstream targets are identified.

## Required pipeline
1. Resolve exact GKI base and downstream source revisions; unresolved pins block build promotion.
2. Build kernel artifacts in the GKILinux-owned pipeline using a declared BDFS environment/namespace where applicable.
3. Emit immutable artifact digests and evidence for toolchain, defconfig, ABI/KMI, module inputs, boot/vendor_boot/init_boot/dtbo/device-tree and signing state as applicable.
4. Use IES/AIE only for explicitly supported, disposable Linux/Android userspace test workloads. A kernel boot test requires a separately qualified emulator, VM or physical-device backend with exact GKI/device support.
5. Bind evidence to IES provider version, target descriptor, artifact digest, test environment, result and cleanup state.
6. Keep production kernel/artifact rollout behind a separate target-specific production adapter with staged rollout, scoped authorization, independent approval, readback and rollback.

FSA owns Git source synchronization and review. IES does not decide that a kernel is GKI-compatible and does not replace device-specific boot, AVB, vendor module or OTA qualification.

## Safety and status
Unknown capabilities fail closed. No fabricated source pins, device targets, vendor-module compatibility or boot support. No proprietary input retrieval, signing-key access, production fallback or cross-device artifact reuse. Current status is contract-only; GKI kernel build/boot validation is not-run; downstream overlay inventory remains pending; production is disabled.