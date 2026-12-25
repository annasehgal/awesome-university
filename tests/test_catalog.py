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
