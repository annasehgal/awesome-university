import copy
import socket
import sys
import unittest
from pathlib import Path
from unittest.mock import patch

from jsonschema import ValidationError

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from catalog import audit, load, md, render, validator
from links import batch, check, classify


class ReviewTests(unittest.TestCase):
    def test_generated_markdown_text_escapes_link_delimiters(self):
        self.assertEqual(
            md("Course](https://evil.example) [x]"),
            "Course\\]\\(https://evil\\.example\\) \\[x\\]",
        )

    def test_duplicate_resource_ids_are_reported(self):
        providers, platforms, subjects, records, _ = load()
        duplicate = copy.deepcopy(records[0])
        duplicate["series"] = "distinct-series"
        duplicate["title"] = "Distinct title"
        duplicate["edition"] = "distinct-edition"
        duplicate["code"] = None
        duplicate["website"] = "https://example.invalid/distinct"
        duplicate["verification"]["sources"] = [duplicate["website"]]

        errors, _ = audit(providers, platforms, subjects, [records[0], duplicate])

        self.assertTrue(any("duplicate id" in message for message in errors), errors)

    def test_invalid_resource_metadata_fails_schema_validation(self):
        _, _, _, records, _ = load()
        invalid = copy.deepcopy(records[0])
        invalid["access"] = "free-ish"

        with self.assertRaises(ValidationError):
            validator("resource").validate(invalid)

    def test_website_must_be_in_verification_sources(self):
        providers, platforms, subjects, records, _ = load()
        invalid = copy.deepcopy(records[0])
        invalid["verification"]["sources"].remove(invalid["website"])

        errors, _ = audit(providers, platforms, subjects, [invalid])

        self.assertTrue(any("website missing from sources" in message for message in errors), errors)

    def test_broken_provider_platform_and_subject_references_are_reported(self):
        providers, platforms, subjects, records, _ = load()
        invalid = copy.deepcopy(records[0])
        invalid["provider"] = "missing-provider"
        invalid["platform"] = "missing-platform"
        invalid["subjects"] = ["missing-subject"]

        errors, _ = audit(providers, platforms, subjects, [invalid])

        self.assertTrue(any("invalid provider or platform" in message for message in errors), errors)
        self.assertTrue(any("unknown subject" in message for message in errors), errors)

    def test_platform_provider_must_match_resource_provider(self):
        providers, platforms, subjects, records, _ = load()
        platform_id = next(iter(platforms))
        invalid = copy.deepcopy(records[0])
        invalid["platform"] = platform_id
        invalid["provider"] = next(
            provider for provider in providers
            if provider != platforms[platform_id]["provider"]
        )

        errors, _ = audit(providers, platforms, subjects, [invalid])

        self.assertTrue(any("invalid provider or platform" in message for message in errors), errors)

    def test_generated_indexes_match_catalog_data(self):
        data = load()

        for path, expected in render(*data).items():
            with self.subTest(path=path):
                self.assertEqual(Path(path).read_text(encoding="utf8"), expected)

    def test_response_categories(self):
        for code, label in [(302, "redirect"), (403, "restricted or blocked"),
                            (404, "possibly broken"), (429, "rate limited"),
                            (503, "temporary failure")]:
            self.assertEqual(classify(code, b""), label)
        self.assertEqual(classify(200, b"Enable JavaScript"), "possible JS or challenge")

    def test_dns_errors_are_reported_without_raising(self):
        with patch("links.socket.getaddrinfo", side_effect=socket.gaierror("lookup failed")):
            result = check("https://example.com/course")

        self.assertEqual(result, ("network or TLS error", "gaierror"))

    def test_private_dns_addresses_are_blocked(self):
        with patch("links.socket.getaddrinfo", return_value=[
            (socket.AF_INET, socket.SOCK_STREAM, 6, "", ("127.0.0.1", 443)),
        ]):
            result = check("https://example.com/course")

        self.assertEqual(result, ("blocked address", "-"))

    def test_batch_defers_remaining_urls_after_rate_limit(self):
        urls = ["https://example.com/1", "https://example.com/2", "https://example.com/3"]
        with patch("links.check", return_value=("rate limited", "429")) as check_url:
            results = batch(urls)

        self.assertEqual(
            results,
            [
                ("rate limited", "429", urls[0]),
                ("deferred after 429", "-", urls[1]),
                ("deferred after 429", "-", urls[2]),
            ],
        )
        check_url.assert_called_once_with(urls[0])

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
