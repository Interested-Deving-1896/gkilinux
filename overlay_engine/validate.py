#!/usr/bin/env python3
"""Validate the GKI family manifest without building or executing targets."""
import argparse
import json
from pathlib import Path

REQUIRED_OVERLAY = {
    "id", "display_name", "source", "revision", "status", "validation",
    "capabilities", "isolated_artifacts", "artifact_namespace",
    "abi_kmi", "toolchain", "defconfig", "vendor_modules",
    "boot_artifacts", "license_review"
}
STATUSES = {"planned", "experimental", "existing_external_target", "existing_project_target", "design_only"}
VALIDATION = {"not_run", "unknown", "passed", "failed"}


def validate(data):
    errors = []
    if not isinstance(data, dict):
        return ["manifest must be a JSON object"]
    if data.get("contract_version") != 1:
        errors.append("contract_version must be 1")
    if data.get("engine") != "shared-overlay-engine":
        errors.append("engine must be shared-overlay-engine")
    if data.get("family") != "gkilinux":
        errors.append("family must be gkilinux")
    if data.get("status") not in {"inventory_pending", "active"}:
        errors.append("status must be inventory_pending or active")
    base = data.get("base")
    if not isinstance(base, dict) or base.get("id") != "gki-base":
        errors.append("base.id must be gki-base")
    else:
        source = base.get("source")
        if not isinstance(source, dict) or not isinstance(source.get("repository"), str):
            errors.append("base.source.repository is required")
        elif source.get("revision") is not None and not isinstance(source.get("revision"), str):
            errors.append("base.source.revision must be an immutable string or null")
        if isinstance(source, dict) and source.get("revision") is None and source.get("pin_status") != "unresolved":
            errors.append("base.source.pin_status must be 'unresolved' while the revision is null")
    policy = data.get("overlay_policy")
    if not isinstance(policy, dict):
        errors.append("overlay_policy is required")
    else:
        fixed = {
            "inheritance": "base_contract_only",
            "kernel_and_binary_sharing": False,
            "implicit_vendor_module_compatibility": False,
            "unknown_capabilities": "fail_closed",
            "artifact_isolation": True,
            "target_validation_required": True,
            "proprietary_inputs_require_explicit_license_review": True,
        }
        for key, expected in fixed.items():
            if policy.get(key) != expected:
                errors.append(f"overlay_policy.{key} must be {expected!r}")
        if not isinstance(policy.get("sensitive_artifacts"), list) or not policy["sensitive_artifacts"]:
            errors.append("overlay_policy.sensitive_artifacts must be a non-empty array")
    overlays = data.get("overlays")
    if not isinstance(overlays, list):
        errors.append("overlays must be an array")
        return errors
    if data.get("status") == "active" and not overlays:
        errors.append("active family requires at least one inventoried overlay")
    seen = set()
    for index, item in enumerate(overlays):
        prefix = f"overlays[{index}]"
        if not isinstance(item, dict):
            errors.append(prefix + " must be an object")
            continue
        missing = REQUIRED_OVERLAY - set(item)
        if missing:
            errors.append(prefix + " missing fields: " + ", ".join(sorted(missing)))
            continue
        oid = item["id"]
        if not isinstance(oid, str) or not oid:
            errors.append(prefix + ".id must be non-empty")
        elif oid in seen:
            errors.append("duplicate overlay id: " + oid)
        else:
            seen.add(oid)
        if item["status"] not in STATUSES:
            errors.append(prefix + ".status is invalid")
        if item["validation"] not in VALIDATION:
            errors.append(prefix + ".validation is invalid")
        if item["isolated_artifacts"] is not True:
            errors.append(prefix + ".isolated_artifacts must be true")
        if not isinstance(item["artifact_namespace"], str) or not item["artifact_namespace"]:
            errors.append(prefix + ".artifact_namespace must be non-empty")
        if not isinstance(item["capabilities"], list):
            errors.append(prefix + ".capabilities must be an array")
        if item["revision"] is not None and (not isinstance(item["revision"], str) or not item["revision"]):
            errors.append(prefix + ".revision must be immutable string or null")
        if item["revision"] is None and item["status"] not in {"planned", "design_only"}:
            errors.append(prefix + " cannot claim a target status without an immutable source revision")
        if item["license_review"] not in {"pending", "approved", "not_required", "rejected"}:
            errors.append(prefix + ".license_review is invalid")
    if data.get("status") == "active" and isinstance(base, dict):
        source = base.get("source", {})
        if not isinstance(source, dict) or not source.get("revision"):
            errors.append("active family requires an immutable base source revision")
    return errors


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("manifest", nargs="?", default="overlays/manifest.json")
    args = parser.parse_args()
    try:
        data = json.loads(Path(args.manifest).read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        parser.error(str(exc))
    errors = validate(data)
    if errors:
        for error in errors:
            print("ERROR: " + error)
        return 1
    print("OK: gkilinux (%d inventoried overlays; status=%s)" % (len(data["overlays"]), data["status"]))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
