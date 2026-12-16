import copy
import importlib.util
import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location("gki_validate", ROOT / "overlay_engine" / "validate.py")
MODULE = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(MODULE)


class GKIManifestTests(unittest.TestCase):
    def setUp(self):
        self.manifest = json.loads((ROOT / "overlays" / "manifest.json").read_text())

    def test_inventory_pending_base_is_valid_without_invented_overlays(self):
        self.assertEqual(MODULE.validate(self.manifest), [])
        self.assertEqual(self.manifest["overlays"], [])
        self.assertEqual(self.manifest["status"], "inventory_pending")

    def test_active_family_requires_real_overlay_and_pinned_base(self):
        candidate = copy.deepcopy(self.manifest)
        candidate["status"] = "active"
        self.assertTrue(any("at least one inventoried overlay" in e for e in MODULE.validate(candidate)))

    def test_vendor_module_compatibility_cannot_be_inferred(self):
        candidate = copy.deepcopy(self.manifest)
        candidate["overlay_policy"]["implicit_vendor_module_compatibility"] = True
        self.assertTrue(any("implicit_vendor_module_compatibility" in e for e in MODULE.validate(candidate)))

    def test_artifact_isolation_is_mandatory(self):
        candidate = copy.deepcopy(self.manifest)
        candidate["overlay_policy"]["artifact_isolation"] = False
        self.assertTrue(any("artifact_isolation" in e for e in MODULE.validate(candidate)))

    def test_unpinned_base_must_be_explicitly_unresolved(self):
        candidate = copy.deepcopy(self.manifest)
        candidate["base"]["source"]["pin_status"] = "guessed"
        self.assertTrue(any("pin_status" in e for e in MODULE.validate(candidate)))

    def test_base_required_fields_are_enforced_by_runtime_validator(self):
        candidate = copy.deepcopy(self.manifest)
        del candidate["base"]["owns"]
        errors = MODULE.validate(candidate)
        self.assertTrue(any("base missing fields" in e for e in errors))
        candidate = copy.deepcopy(self.manifest)
        del candidate["base"]["source"]["revision"]
        errors = MODULE.validate(candidate)
        self.assertTrue(any("base.source missing fields" in e for e in errors))

    def test_manifest_rejects_unknown_fields_like_its_schema(self):
        candidate = copy.deepcopy(self.manifest)
        candidate["unexpected"] = True
        self.assertTrue(any("unknown fields" in e for e in MODULE.validate(candidate)))
        candidate = copy.deepcopy(self.manifest)
        candidate["base"]["unexpected"] = True
        self.assertTrue(any("base has unknown fields" in e for e in MODULE.validate(candidate)))

    def test_candidate_inventory_rejects_unknown_fields_like_its_schema(self):
        sources = json.loads((ROOT / "sources" / "candidates.json").read_text())
        sources["unexpected"] = True
        self.assertTrue(any("unknown fields" in e for e in MODULE.validate_candidates(sources)))
        sources = json.loads((ROOT / "sources" / "candidates.json").read_text())
        sources["sources"][0]["unexpected"] = True
        self.assertTrue(any("unknown fields" in e for e in MODULE.validate_candidates(sources)))

    def test_repository_url_rejects_malformed_https_authority(self):
        candidate = copy.deepcopy(self.manifest)
        candidate["base"]["source"]["repository"] = "https://example.com:invalid/repository"
        self.assertTrue(any("repository must be an HTTPS URL" in e for e in MODULE.validate(candidate)))

    def test_repository_url_rejects_empty_user_information(self):
        candidate = copy.deepcopy(self.manifest)
        candidate["base"]["source"]["repository"] = "https://@example.com/repository"
        self.assertTrue(any("repository must be an HTTPS URL" in e for e in MODULE.validate(candidate)))

    def test_unhashable_overlay_status_returns_validation_error(self):
        candidate = copy.deepcopy(self.manifest)
        item = {
            "id": "device-a", "display_name": "Device A", "source": "https://example.invalid/a",
            "revision": None, "status": [], "validation": "not_run", "capabilities": [],
            "isolated_artifacts": True, "artifact_namespace": "device-a", "abi_kmi": {},
            "toolchain": {}, "defconfig": "pending", "vendor_modules": [], "boot_artifacts": [],
            "license_review": "pending"
        }
        candidate["overlays"] = [item]
        self.assertTrue(any("status is invalid" in e for e in MODULE.validate(candidate)))

    def test_unhashable_base_pin_status_returns_validation_error(self):
        candidate = copy.deepcopy(self.manifest)
        candidate["base"]["source"]["revision"] = "a" * 40
        candidate["base"]["source"]["pin_status"] = []
        self.assertTrue(MODULE.validate(candidate))


    def test_duplicate_overlay_ids_are_rejected(self):
        item = {
            "id": "aosp-device-a", "display_name": "Device A", "source": "https://example.invalid/a",
            "revision": "abc123", "status": "planned", "validation": "not_run", "capabilities": [],
            "isolated_artifacts": True, "artifact_namespace": "aosp-device-a", "abi_kmi": {},
            "toolchain": {}, "defconfig": "pending", "vendor_modules": [], "boot_artifacts": [],
            "license_review": "pending"
        }
        candidate = copy.deepcopy(self.manifest)
        candidate["overlays"] = [item, copy.deepcopy(item)]
        self.assertTrue(any("duplicate overlay id" in e for e in MODULE.validate(candidate)))

    def test_nine_source_components_remain_unqualified_candidates(self):
        sources = json.loads((ROOT / "sources" / "candidates.json").read_text())
        self.assertEqual(len(sources["sources"]), 9)
        self.assertTrue(all(item["pin_status"] == "candidate_only" for item in sources["sources"]))
        self.assertTrue(all(len(item["observed_latest_commit"]) == 40 for item in sources["sources"]))


    def test_malformed_family_status_returns_errors_not_type_error(self):
        candidate = copy.deepcopy(self.manifest)
        candidate["status"] = []
        self.assertTrue(MODULE.validate(candidate))

    def test_non_immutable_overlay_revision_is_rejected(self):
        item = {
            "id": "device-a", "display_name": "Device A", "source": "https://example.invalid/a",
            "revision": "main", "status": "planned", "validation": "not_run", "capabilities": [],
            "isolated_artifacts": True, "artifact_namespace": "device-a", "abi_kmi": {},
            "toolchain": {}, "defconfig": "pending", "vendor_modules": [], "boot_artifacts": [],
            "license_review": "pending"
        }
        candidate = copy.deepcopy(self.manifest)
        candidate["overlays"] = [item]
        self.assertTrue(any("full immutable commit" in e for e in MODULE.validate(candidate)))

    def test_candidate_inventory_has_explicit_unqualified_gates(self):
        sources = json.loads((ROOT / "sources" / "candidates.json").read_text())
        self.assertEqual(MODULE.validate_candidates(sources), [])
        self.assertTrue(all(item["qualification_status"] == "unqualified" for item in sources["sources"]))
        self.assertTrue(all(set(item["qualification_gates"]) == {
            "provenance", "license", "branch_intent", "compatibility", "reproducibility"
        } for item in sources["sources"]))

    def test_candidate_cannot_be_promoted_by_changing_pin_status_alone(self):
        sources = json.loads((ROOT / "sources" / "candidates.json").read_text())
        sources["sources"][0]["pin_status"] = "approved"
        self.assertTrue(any("candidate_only" in e for e in MODULE.validate_candidates(sources)))

    def test_malformed_candidate_shapes_are_rejected(self):
        sources = json.loads((ROOT / "sources" / "candidates.json").read_text())
        sources["sources"][0]["qualification_gates"] = None
        self.assertTrue(MODULE.validate_candidates(sources))


if __name__ == "__main__":
    unittest.main()
