import copy
import sys
import unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from catalog import load, audit
from links import classify


class ReviewTests(unittest.TestCase):
    def test_duplicate_and_missing_evidence(self):
        providers, platforms, subjects, records, _ = load()
        duplicate = copy.deepcopy(records[0])
        duplicate["verification"]["sources"] = []
        errors, _ = audit(providers, platforms, subjects, [records[0], duplicate])
        self.assertTrue(any("duplicate" in message for message in errors))
        self.assertTrue(any("missing from sources" in message for message in errors))

    def test_response_categories(self):
        for code, label in [(302, "redirect"), (403, "restricted or blocked"),
                            (404, "possibly broken"), (429, "rate limited"),
                            (503, "temporary failure")]:
            self.assertEqual(classify(code, b""), label)
        self.assertEqual(classify(200, b"Enable JavaScript"), "possible JS or challenge")

    def test_shared_repository_is_a_warning_not_a_duplicate_error(self):
        providers, platforms, subjects, records, _ = load()
        first = copy.deepcopy(records[0])
        second = copy.deepcopy(records[0])
        second["id"] = "shared-repository-review-test"
        second["series"] = "shared-repository-review-test"
        second["title"] = "Shared Repository Review Test"
        second["website"] = "https://example.com/shared-repository-review-test"
        second["verification"]["sources"] = ["https://example.com/shared-repository-review-test"]
        shared = "https://github.com/stanford-cs336/assignment1-basics/tree/main"
        first["materials"]["assignments"] = shared
        second["materials"]["assignments"] = shared
        errors, warnings = audit(providers, platforms, subjects, [first, second])
        self.assertFalse(any("duplicate" in message for message in errors))
        self.assertTrue(any("Shared repository" in message for message in warnings))

    def test_p0_provider_leads_are_present(self):
        providers, _, _, _, _ = load()
        ids = [
            "cambridge-university",
            "hugging-face-research",
            "iit-delhi",
            "kubernetes-tutorials",
            "meta-fair",
            "national-taiwan-university",
            "openmined",
            "purdue",
        ]
        for provider_id in ids:
            self.assertTrue(providers[provider_id]["lead"])
