# AOSP Stack Build Framework

## Decision

Gkilinux adopts [BDFS](https://github.com/Interested-Deving-1896/btrfs-dwarfs-framework) as the **shared OS build-engine layer** for Android/AOSP alongside its Debian, Devuan, and Ubuntu pipeline families. BDFS is responsible for the Android family backend and build lifecycle; Gkilinux remains authoritative for GKI base/overlay contracts, target/source inventory, and qualification policy. [incus-waydroid-toolkit](https://github.com/Interested-Deving-1896/incus-waydroid-toolkit) is a consumer-facing Waydroid/Incus integration and delegates build requests to BDFS. Neither BDFS nor the toolkit replaces upstream AOSP, kernel, or downstream source authorities.

This is an architecture contract and source-mapping plan. It does not assert that every listed stack already has a working build backend, that the toolkit currently performs complete source builds, or that any target is qualified.

## Verified toolkit boundary

The inspected toolkit declares itself as a Waydroid management suite (version 0.2.0, Python >=3.11). Its CLI lists variants including Waydroid, BlissOS, AOSP, GrapheneOS, LineageOS, Cuttlefish, BassOS, and custom. A listed variant is only an exposed choice; it is not proof of a complete, reproducible backend.

The current build adapter delegates to `eggs android build` in `penguins-eggs`, then reads `waydroid-image-manifest.json`. If `eggs` is absent, the adapter can run `npm install -g penguins-eggs`. The cloud action inspected installs and initializes Waydroid using a prebuilt image. These are useful orchestration/runtime integration points, but they do not establish that the toolkit itself syncs and builds each upstream AOSP source tree.

The toolkit's LICENSE file is GNU GPL version 3. Any code reuse, linking, packaging, distribution, or derivative integration must receive an explicit GPL-3.0 compatibility and obligations review before adoption in a distributable component.

## Responsibility split

| Layer | Owner | Responsibility |
|---|---|---|
| Product and target contract | Gkilinux | Product IDs, target matrix, source manifests, immutable revisions, policies, evidence and output contracts |
| Orchestration and Incus integration | incus-waydroid-toolkit | Common CLI/API, job lifecycle, Incus/container integration, image management and adapter coordination |
| Build implementation | Versioned backend adapters | Actual source sync, dependency/toolchain setup, build invocation, packaging and deterministic output handling |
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
| Waydroid | Waydroid project source plus the Android image source/build recipe actually used | Toolkit has Waydroid runtime integration; source-build path unqualified |
| Cuttlefish | AOSP/Cuttlefish authoritative source manifests and host/guest build definitions | Variant is exposed by toolkit CLI; backend not verified |
| BlissOS / BassOS / other derivatives | Each project's own authoritative manifest and target definitions | Not inventoried or qualified |

Do not infer that one AOSP manifest covers all derivatives. Each family may use a different manifest, branch policy, patch stack, device matrix, licensing model, and build environment. Populate canonical URLs and revisions only after checking the upstream project's own documentation and repository metadata.

## Backend contract

A future backend should implement a versioned, provider-neutral contract with these stages:

1. **Resolve:** validate target ID and policy; resolve upstream manifest and immutable revisions without executing untrusted project scripts.
2. **Acquire:** fetch only declared sources; verify remote identity and object hashes; support offline/cache mode without changing provenance.
3. **Prepare:** provision a pinned, isolated toolchain and host environment; record all dependency versions.
4. **Build:** invoke a target-specific recipe in an isolated workspace with least privilege and explicit resource/network policy.
5. **Package:** emit only declared artifacts; isolate product/device namespaces and never share signing material or proprietary inputs implicitly.
6. **Attest:** produce a machine-readable manifest containing source pins, toolchain, recipe, environment, artifact hashes, license inventory and logs.
7. **Qualify:** run declared static, unit, ABI/KMI, integration, emulator/Incus and device tests as applicable; distinguish skipped, unavailable, failed and passed checks.

The adapter must not auto-install floating global dependencies, resolve moving branches during a release build, or forward arbitrary extra arguments without policy validation. In particular, the toolkit's current global npm auto-install behavior must be disabled or replaced by an explicitly pinned, isolated dependency-install step before it is used in a trusted reproducible build pipeline.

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
3. Define the backend interface and toolkit integration adapter without invoking build commands.
4. Review toolkit GPL-3.0 obligations and replace floating/global dependency installation with pinned isolated dependencies.
5. Identify and independently verify each upstream manifest, target matrix and build recipe.
6. Add offline schema/validator tests for source authority, immutable revisions, provenance and qualification states.
7. Only after the applicable authorization gates are separately cleared, run controlled builds and qualification tests.

## Current boundary

This document authorizes no build, source checkout, proprietary input retrieval, signing, boot/device test, release, deployment, PR update, PR-event CI, merge, default-branch write, or mirror propagation. The current Gkilinux work remains on its dedicated feature branch and does not change the existing draft PR.
