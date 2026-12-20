# AOSP Stack Build Framework

## Decision

Gkilinux adopts [BDFS](https://github.com/Interested-Deving-1896/btrfs-dwarfs-framework) as the **shared OS build-engine layer** for Android/AOSP alongside its Debian, Devuan, and Ubuntu pipeline families. BDFS is responsible for the Android family backend and build lifecycle; Gkilinux remains authoritative for GKI base/overlay contracts, target/source inventory, and qualification policy. [incus-waydroid-toolkit](https://github.com/Interested-Deving-1896/incus-waydroid-toolkit) is a consumer-facing Waydroid/Incus integration and delegates build requests to BDFS. Neither BDFS nor the toolkit replaces upstream AOSP, kernel, or downstream source authorities.

This is an architecture contract and source-mapping plan. It does not assert that every listed stack already has a working build backend, that the toolkit currently performs complete source builds, or that any target is qualified.

## Verified toolkit boundary

The inspected toolkit is a Waydroid management suite (version 0.2.0, Python >=3.11). Its CLI exposes Android-family variants, but an exposed choice is not proof of a complete, reproducible backend.

The former builder delegated to `eggs android build` in `penguins-eggs` and could globally install that package with npm. The replacement branch removes that subprocess delegation and global auto-install behavior and introduces a versioned BDFS consumer adapter. The adapter contract is documented in the toolkit's `docs/bdfs-build-backend.md`; it does not claim that BDFS's corresponding command is already implemented. The toolkit's cloud action also uses a prebuilt Waydroid image, which is runtime/test integration rather than source-build evidence.

The toolkit's LICENSE is GNU GPL version 3. Any code reuse, linking, packaging, distribution, or derivative integration requires an explicit GPL-3.0 compatibility and obligations review.

## Responsibility split

| Layer | Owner | Responsibility |
|---|---|---|
| Product and target contract | Gkilinux | Product IDs, target matrix, source manifests, immutable revisions, policies, evidence and output contracts |
| Shared OS build engine | BDFS | Common job lifecycle, isolated workspaces, source provenance, family backends, packaging, artifact manifests and attestations |
| Waydroid/Incus consumer | incus-waydroid-toolkit | User-facing CLI/API, Incus/container lifecycle, image management and versioned BDFS adapter |
| Family build implementation | BDFS family backends | Source sync, dependency/toolchain setup, target-specific build invocation, packaging and deterministic output handling |
| Authoritative source | Each upstream project | Source code, manifest branches/tags, release policy and upstream provenance |
| Qualification | Gkilinux gates plus independent review | License, provenance, reproducibility, compatibility, security and target-specific test evidence |

Gkilinux must remain usable without treating BDFS or toolkit implementation details as source authority. BDFS family backends must be independently versioned; consumer adapters must expose stable, versioned interfaces.

## Source-of-truth rules

Every target must declare, at minimum:

- upstream project and canonical manifest/repository URL;
- exact manifest branch/tag and immutable manifest commit;
- every included source project and immutable revision as resolved by that manifest;
- source role (platform, kernel, bootloader, device tree, vendor, firmware, host tooling);
- license identifier and provenance evidence per component;
- target product/device, architecture, Android release/API level, kernel branch, ABI/KMI and toolchain;
- build recipe and dependency/toolchain versions;
- output artifact inventory, hashes, provenance attestation and test evidence.

A toolkit repository, local mirror, build wrapper, fork, or cached checkout must never silently replace the upstream authority. Mirrors may accelerate retrieval but must preserve the upstream URL and immutable object identity.

## Stack mapping

The following are target families to support through the common framework, not currently qualified builds:

| Stack family | Authoritative source requirement | Current Gkilinux status |
|---|---|---|
| AOSP platform | Android Open Source Project manifest and its pinned project revisions | Source manifest/revision and product targets not yet inventoried |
| Android Common Kernel / GKI | Android Common Kernel upstream manifest/branch plus exact kernel revision and matching toolchain/KMI | Base candidate URL exists; canonical branch and immutable revision unresolved |
| LineageOS | LineageOS authoritative platform manifest and target/device manifests | Not inventoried or qualified |
| GrapheneOS | GrapheneOS authoritative platform manifest and supported device source definitions | Not inventoried or qualified |
| Waydroid | Waydroid project source plus the Android image source/build recipe actually used | Runtime integration exists; source-build path unqualified |
| Cuttlefish | AOSP/Cuttlefish authoritative source manifests and host/guest build definitions | Variant is exposed by toolkit CLI; backend not verified |
| BlissOS / BassOS / other derivatives | Each project's own authoritative manifest and target definitions | Not inventoried or qualified |

Do not infer that one AOSP manifest covers all derivatives. Each family may use a different manifest, branch policy, patch stack, device matrix, licensing model, and build environment. Populate canonical URLs and revisions only after checking the upstream project's own documentation and repository metadata.

## BDFS backend contract

BDFS owns the common build lifecycle: resolve, acquire, prepare, build, package, attest, and qualify. Android is a distinct family backend, not a special case inside Debian/Devuan/Ubuntu packaging. It must consume Gkilinux's approved target/source metadata while preserving upstream source authority.

The Waydroid Toolkit adapter uses the proposed `bdfs.android-build.v1` protocol, invoked as `bdfs-os build android --request-stdin`. The request is JSON on stdin, the image manifest is JSON on stdout, and logs are written to stderr. BDFS must implement and test this dedicated `bdfs-os` command before the toolkit adapter can perform a real build. The existing `bdfs` executable is the BTRFS/DwarFS filesystem-management CLI, and `eggs-ai` is a separate Penguins-Eggs AI assistant; neither is the OS build service. The adapter does not install a build engine, invoke `penguins-eggs`, or forward arbitrary shell arguments.

The backend must not auto-install floating global dependencies, resolve moving branches during a release build, or share product/device artifacts or signing material implicitly.

## Fail-closed qualification gates

A target remains `candidate_only` / `unqualified` until all required evidence is present:

- provenance and immutable source identity;
- license and redistribution review;
- branch/release intent;
- architecture, device, ABI/KMI and toolchain compatibility;
- reproducibility and artifact integrity;
- security review of build scripts/actions and privilege boundaries;
- target-specific test evidence and independent review.

An exposed CLI variant, successful metadata validation, prebuilt image launch, or successful orchestration step is not a build qualification. A skipped test is not a pass. Unknown and unsupported targets must fail closed.

## Immediate implementation sequence

1. Preserve the current GKI candidate inventory and its nine entries as unqualified discovery records.
2. Add a separate target/source-manifest inventory for AOSP platform and each downstream family; do not turn the nine kernel/tooling candidates into downstream OS targets.
3. Implement the BDFS Android family backend and its versioned request/result protocol; keep the toolkit as a consumer.
4. Review toolkit GPL-3.0 obligations and keep all build dependencies pinned and isolated.
5. Identify and independently verify each upstream manifest, target matrix and build recipe.
6. Add offline schema/validator tests for source authority, immutable revisions, provenance and qualification states.
7. Only after the applicable authorization gates are separately cleared, run controlled builds and qualification tests.

## Current boundary

This document authorizes no build, source checkout, proprietary input retrieval, signing, boot/device test, release, deployment, PR update, PR-event CI, merge, default-branch write, or mirror propagation. The current Gkilinux work remains on its dedicated feature branch and does not change the existing draft PR.
