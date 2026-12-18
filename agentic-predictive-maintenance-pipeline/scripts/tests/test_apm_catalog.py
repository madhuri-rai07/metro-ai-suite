# SPDX-FileCopyrightText: (C) 2026 Intel Corporation
# SPDX-License-Identifier: Apache-2.0

"""Check catalog selection boundaries and consistency with deployed configuration."""

import importlib.util
import json
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[2]
SPEC = importlib.util.spec_from_file_location("apm_catalog", ROOT / "scripts/apm_catalog.py")
CATALOG = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(CATALOG)


class CatalogTests(unittest.TestCase):
    def test_unknown_ids_and_paths_are_rejected(self):
        for value in ("gas-detection-multimodal", "../gas-detection", "", None, []):
            with self.subTest(value=value), self.assertRaises(ValueError):
                CATALOG.get_use_case(value)

    def test_callers_cannot_mutate_shared_catalog(self):
        first = CATALOG.get_use_case("gas-detection")
        first["classes"].clear()
        first["model"]["revision"] = "invented"
        second = CATALOG.get_use_case("gas-detection")
        self.assertTrue(second["classes"])
        self.assertIsNone(second["model"]["revision"])

    def test_catalog_matches_use_case_policies_and_pipeline_devices(self):
        for entry in CATALOG.list_use_cases()["use_cases"]:
            with self.subTest(use_case=entry["use_case_id"]):
                directory = ROOT / entry["directory"]
                policy = json.loads((directory / "configs/policy_fallback.json").read_text())
                self.assertEqual(set(entry["classes"]), set(policy["thresholds"]))
                pipelines = json.loads(
                    (directory / "configs/pipeline-server-config.json").read_text()
                )["config"]["pipelines"]
                for device in entry["configured_devices"]:
                    self.assertTrue(any(
                        f"device={device} " in pipeline["pipeline"] for pipeline in pipelines
                    ))
                revision = entry["model"]["revision"]
                if revision:
                    self.assertTrue(all(revision in p["pipeline"] for p in pipelines))
                self.assertTrue((ROOT / entry["documentation"]).is_file())


if __name__ == "__main__":
    unittest.main()
