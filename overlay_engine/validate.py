#!/usr/bin/env python3
"""Fail-closed, offline validation for GKI manifests and candidate inventories."""
import argparse
import json
import re
from pathlib import Path
from urllib.parse import urlparse

COMMIT_RE = re.compile(r"^(?:[0-9a-f]{40}|[0-9a-f]{64})$")
OVERLAY_STATUSES = {"planned", "experimental", "existing_external_target", "existing_project_target", "design_only"}
VALIDATION_STATES = {"not_run", "unknown", "passed", "failed"}
LICENSE_STATES = {"pending", "approved", "not_required", "rejected"}
CANDIDATE_FIELDS = {"id", "repository", "default_branch", "observed_latest_commit", "pin_status", "role", "qualification"}


def _is_text(value):
    return isinstance(value, str) and bool(value.strip())


def _unknown_fields(value, allowed):
    """Return unexpected object keys in stable order."""
    return sorted(set(value) - set(allowed))


def _is_https_url(value):
    if not _is_text(value):
        return False
    try:
        parsed = urlparse(value)
        # Accessing .port validates numeric range and syntax; hostname rejects empty authorities.
        hostname = parsed.hostname
        port = parsed.port
        return (
            parsed.scheme == "https"
            and bool(hostname)
            and "@" not in parsed.netloc
            and not parsed.username
            and not parsed.password
            and not any(character.isspace() for character in value)
            and not parsed.query
            and not parsed.fragment
            and (port is None or 1 <= port <= 65535)
        )
    except ValueError:
        return False


def validate(data):
    """Validate manifest structure without assuming malformed nested values are mappings."""
    errors = []
    if not isinstance(data, dict):
        return ["manifest must be a JSON object"]
    unknown = _unknown_fields(data, {"contract_version", "engine", "family", "status", "base", "overlay_policy", "overlays"})
    if unknown:
        errors.append("manifest has unknown fields: " + ", ".join(unknown))
    if type(data.get("contract_version")) is not int or data["contract_version"] != 1:
        errors.append("contract_version must be integer 1")
    if data.get("engine") != "shared-overlay-engine":
        errors.append("engine must be shared-overlay-engine")
    if data.get("family") != "gkilinux":
        errors.append("family must be gkilinux")
    family_status = data.get("status")
    if not isinstance(family_status, str) or family_status not in {"inventory_pending", "active"}:
        errors.append("status must be inventory_pending or active")

    base = data.get("base")
    base_source = None
    if not isinstance(base, dict):
        errors.append("base must be an object")
    else:
        unknown = _unknown_fields(base, {"id", "source", "owns"})
        if unknown:
            errors.append("base has unknown fields: " + ", ".join(unknown))
        missing_base = {"id", "source", "owns"} - set(base)
        if missing_base:
            errors.append("base missing fields: " + ", ".join(sorted(missing_base)))
        if base.get("id") != "gki-base":
            errors.append("base.id must be gki-base")
        owns = base.get("owns")
        if not isinstance(owns, list) or any(not _is_text(x) for x in owns):
            errors.append("base.owns must be an array of non-empty strings")
        base_source = base.get("source")
        if not isinstance(base_source, dict):
            errors.append("base.source must be an object")
        else:
            unknown = _unknown_fields(base_source, {"repository", "revision", "pin_status"})
            if unknown:
                errors.append("base.source has unknown fields: " + ", ".join(unknown))
            missing_source = {"repository", "revision", "pin_status"} - set(base_source)
            if missing_source:
                errors.append("base.source missing fields: " + ", ".join(sorted(missing_source)))
            if not _is_https_url(base_source.get("repository")):
                errors.append("base.source.repository must be an HTTPS URL")
            revision = base_source.get("revision")
            if revision is not None and (not isinstance(revision, str) or not COMMIT_RE.fullmatch(revision)):
                errors.append("base.source.revision must be a full 40- or 64-character hexadecimal commit or null")
            if revision is None and base_source.get("pin_status") != "unresolved":
                errors.append("base.source.pin_status must be unresolved while revision is null")
            if revision is not None and (not isinstance(base_source.get("pin_status"), str) or base_source.get("pin_status") not in {"verified", "reviewed"}):
                errors.append("a pinned base revision requires pin_status verified or reviewed")

    policy = data.get("overlay_policy")
    if not isinstance(policy, dict):
        errors.append("overlay_policy must be an object")
    else:
        unknown = _unknown_fields(policy, {
            "inheritance", "kernel_and_binary_sharing", "implicit_vendor_module_compatibility",
            "unknown_capabilities", "artifact_isolation", "target_validation_required",
            "proprietary_inputs_require_explicit_license_review", "sensitive_artifacts"
        })
        if unknown:
            errors.append("overlay_policy has unknown fields: " + ", ".join(unknown))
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
        sensitive = policy.get("sensitive_artifacts")
        if not isinstance(sensitive, list) or not sensitive or any(not _is_text(x) for x in sensitive):
            errors.append("overlay_policy.sensitive_artifacts must be a non-empty array of strings")

    overlays = data.get("overlays")
    if not isinstance(overlays, list):
        errors.append("overlays must be an array")
        return errors
    if family_status == "active" and not overlays:
        errors.append("active family requires at least one inventoried overlay")
    seen = set()
    required = {"id", "display_name", "source", "revision", "status", "validation",
                "capabilities", "isolated_artifacts", "artifact_namespace", "abi_kmi",
                "toolchain", "defconfig", "vendor_modules", "boot_artifacts", "license_review"}
    for index, item in enumerate(overlays):
        p = f"overlays[{index}]"
        if not isinstance(item, dict):
            errors.append(p + " must be an object")
            continue
        unknown = _unknown_fields(item, required)
        if unknown:
            errors.append(p + " has unknown fields: " + ", ".join(unknown))
        missing = required - set(item)
        if missing:
            errors.append(p + " missing fields: " + ", ".join(sorted(missing)))
            continue
        oid = item.get("id")
        if not _is_text(oid):
            errors.append(p + ".id must be a non-empty string")
        elif oid in seen:
            errors.append("duplicate overlay id: " + oid)
        else:
            seen.add(oid)
        for field in ("display_name", "source", "artifact_namespace", "defconfig"):
            if not _is_text(item.get(field)):
                errors.append(f"{p}.{field} must be a non-empty string")
        revision = item.get("revision")
        if revision is not None and (not isinstance(revision, str) or not COMMIT_RE.fullmatch(revision)):
            errors.append(p + ".revision must be a full immutable commit or null")
        status = item.get("status")
        if not isinstance(status, str) or status not in OVERLAY_STATUSES:
            errors.append(p + ".status is invalid")
        if revision is None and (not isinstance(status, str) or status not in {"planned", "design_only"}):
            errors.append(p + " cannot claim a target status without an immutable source revision")
        validation = item.get("validation")
        if not isinstance(validation, str) or validation not in VALIDATION_STATES:
            errors.append(p + ".validation is invalid")
        if item.get("isolated_artifacts") is not True:
            errors.append(p + ".isolated_artifacts must be true")
        if not isinstance(item.get("capabilities"), list) or any(not _is_text(x) for x in item["capabilities"]):
            errors.append(p + ".capabilities must be an array of non-empty strings")
        for field in ("abi_kmi", "toolchain"):
            if not isinstance(item.get(field), dict):
                errors.append(p + f".{field} must be an object")
        for field in ("vendor_modules", "boot_artifacts"):
            if not isinstance(item.get(field), list) or any(not _is_text(x) for x in item[field]):
                errors.append(p + f".{field} must be an array of strings")
        license_state = item.get("license_review")
        if not isinstance(license_state, str) or license_state not in LICENSE_STATES:
            errors.append(p + ".license_review is invalid")

    if family_status == "active" and isinstance(base_source, dict):
        if not isinstance(base_source.get("revision"), str) or not COMMIT_RE.fullmatch(base_source["revision"]):
            errors.append("active family requires a full immutable base source commit")
    return errors


def validate_candidates(data):
    """Keep discovery records distinct from approved source pins."""
    errors = []
    if not isinstance(data, dict):
        return ["candidate inventory must be a JSON object"]
    unknown = _unknown_fields(data, {"schema_version", "family", "status", "note", "sources"})
    if unknown:
        errors.append("candidate inventory has unknown fields: " + ", ".join(unknown))
    if type(data.get("schema_version")) is not int or data["schema_version"] != 1:
        errors.append("schema_version must be integer 1")
    if data.get("family") != "gkilinux":
        errors.append("candidate inventory family must be gkilinux")
    if data.get("status") != "candidate_source_inventory":
        errors.append("candidate inventory status must be candidate_source_inventory")
    if not _is_text(data.get("note")):
        errors.append("candidate inventory note must be non-empty")
    sources = data.get("sources")
    if not isinstance(sources, list):
        return errors + ["sources must be an array"]
    seen = set()
    for index, item in enumerate(sources):
        p = f"sources[{index}]"
        if not isinstance(item, dict):
            errors.append(p + " must be an object")
            continue
        candidate_allowed = CANDIDATE_FIELDS | {"qualification_status", "evidence_state", "qualification_gates"}
        unknown = _unknown_fields(item, candidate_allowed)
        if unknown:
            errors.append(p + " has unknown fields: " + ", ".join(unknown))
        missing = CANDIDATE_FIELDS - set(item)
        if missing:
            errors.append(p + " missing fields: " + ", ".join(sorted(missing)))
            continue
        sid = item.get("id")
        if not _is_text(sid):
            errors.append(p + ".id must be a non-empty string")
        elif sid in seen:
            errors.append("duplicate candidate id: " + sid)
        else:
            seen.add(sid)
        if not _is_https_url(item.get("repository")):
            errors.append(p + ".repository must be an HTTPS URL")
        if not _is_text(item.get("default_branch")):
            errors.append(p + ".default_branch must be a non-empty string")
        observed = item.get("observed_latest_commit")
        if not isinstance(observed, str) or not COMMIT_RE.fullmatch(observed):
            errors.append(p + ".observed_latest_commit must be a full 40- or 64-character hexadecimal discovery commit")
        if item.get("pin_status") != "candidate_only":
            errors.append(p + ".pin_status must remain candidate_only until separately reviewed")
        if not _is_text(item.get("role")) or not _is_text(item.get("qualification")):
            errors.append(p + " role and qualification must be non-empty strings")
        if item.get("qualification_status") != "unqualified":
            errors.append(p + ".qualification_status must be unqualified until all evidence gates pass")
        gates = item.get("qualification_gates")
        required_gates = {"provenance", "license", "branch_intent", "compatibility", "reproducibility"}
        if (not isinstance(gates, list) or len(gates) != 5
                or any(not isinstance(gate, str) for gate in gates)
                or set(gates) != required_gates):
            errors.append(p + ".qualification_gates must enumerate each of the five required review gates exactly once")
        evidence = item.get("evidence_state")
        if not isinstance(evidence, str) or evidence not in {"partial", "unverified"}:
            errors.append(p + ".evidence_state must be partial or unverified")
    return errors


def _load(path, parser):
    try:
        return json.loads(Path(path).read_text(encoding="utf-8"))
    except (OSError, UnicodeError, json.JSONDecodeError) as exc:
        parser.error(str(exc))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("manifest", nargs="?", default="overlays/manifest.json")
    parser.add_argument("--candidates", default="sources/candidates.json")
    args = parser.parse_args()
    manifest = _load(args.manifest, parser)
    candidates = _load(args.candidates, parser)
    errors = [("manifest: " + e) for e in validate(manifest)]
    errors.extend("candidates: " + e for e in validate_candidates(candidates))
    if errors:
        for error in errors:
            print("ERROR: " + error)
        return 1
    print("OK: gkilinux manifest (%d overlays) and candidate inventory (%d unqualified candidates)" %
          (len(manifest["overlays"]), len(candidates["sources"])))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
