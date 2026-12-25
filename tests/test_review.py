import copy
from datetime import date, timedelta
import os
from pathlib import Path
import re
import sys
import tempfile
import unittest
from unittest.mock import patch

import yaml

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
from accept_report import accept_report
from catalog import audit, load, overdue, render, validator
from links import GUIDES, coverage, discovery_links, report, url_owners


class EvidenceTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.providers, cls.platforms, cls.groups, cls.records, cls.flags = load()

    def errors(self, record):
        validator("resource").validate(record)
        return audit(self.providers, self.platforms, self.groups, [record])[0]

    def test_unsupported_promotion(self):
        r = copy.deepcopy(self.records[0])
        r["verification"].update(level=5, sources=[r["website"]])
        r["materials"] = dict.fromkeys(r["materials"])
        r["access"] = "free-public"
        self.assertEqual(len(self.errors(r)), 4)
        notes = r["verification"]["observations"] = {
            "structure": "One page contains the schedule and prerequisites.",
            "materials": "Read lesson one and its practice questions.",
            "access": "Both opened anonymously. No submissions offered.",
            "progression": "The lesson introduces a method, then quizzes it with feedback.",
        }
        self.assertEqual(self.errors(r), [])
        del notes["materials"]
        self.assertIn("missing materials observation", self.errors(r)[0])

    def test_review_boundary_and_stable_output(self):
        record = self.records[0]
        start = date.fromisoformat(record["verification"]["date"])
        self.assertFalse(overdue([record], start + timedelta(days=180)))
        self.assertEqual(overdue([record], start + timedelta(days=181)), [record["id"]])
        expected = render(self.providers, self.platforms, self.groups, self.records, self.flags)

        class Later(date):
            @classmethod
            def today(cls):
                return date.today() + timedelta(days=365)

        with patch("catalog.date", Later):
            self.assertEqual(render(*load()), expected)

    def test_url_difference(self):
        snapshot = "| <https://a.org/> | <https://old.org/> |"
        self.assertEqual(coverage({"https://a.org/", "https://b.org/"}, snapshot),
                         ({"https://b.org/"}, {"https://old.org/"}))

    def test_guide_entries_are_checked_as_discovery_links(self):
        owners = url_owners(self.providers, self.platforms, self.records)
        for guide in GUIDES:
            entries = list(discovery_links([guide], self.records))
            self.assertTrue(entries)
            for url, owner in entries:
                self.assertIn(owner, owners[url.split("#")[0]])

    def test_guide_rejects_unsafe_or_already_cataloged_urls(self):
        with tempfile.TemporaryDirectory() as temp:
            guide = Path(temp) / "picks.md"
            for url in ("http://example.org/", "https://user@example.org/",
                        self.records[0]["website"] + "#section"):
                guide.write_text(f"| [Example]({url}) | Provider | Topic |\n")
                with self.subTest(url=url), self.assertRaises(ValueError):
                    list(discovery_links([guide], self.records))
            guide.write_text("| [A](https://example.org/topic/) | A |\n"
                             "| [B](https://example.org/topic) | B |\n")
            with self.assertRaisesRegex(ValueError, "duplicate discovery"):
                list(discovery_links([guide], []))

    def test_local_markdown_destinations(self):
        for folder in (Path("."), Path("docs"), Path(".github"), Path(".github/ISSUE_TEMPLATE")):
            for page in folder.glob("*.md"):
                for url in re.findall(r"\]\(([^)]+)\)", page.read_text()):
                    if not url.startswith(("https:", "http:", "#", "mailto:")):
                        self.assertTrue((page.parent / url.split("#")[0]).exists(), (page, url))

    def test_weekly_handoff(self):
        workflow = yaml.safe_load(Path(".github/workflows/weekly-review.yml").read_text())
        self.assertEqual(workflow["permissions"], {"contents": "read"})
        jobs = workflow["jobs"]
        self.assertNotIn("permissions", jobs["report"])
        steps = jobs["publish"]["steps"]
        self.assertEqual(steps[-1]["with"]["add-paths"], "docs/LINK_REPORT.md")
        self.assertIn({"name": "Validate and copy the report as plain text",
                       "run": "python3 -I scripts/accept_report.py"}, steps)
        owners = url_owners(self.providers, self.platforms, self.records)
        with tempfile.TemporaryDirectory() as temp, patch.dict(os.environ, GITHUB_SHA="abc123", RUNNER_TEMP=temp):
            with patch("links.batch", lambda urls: [("responded", "200", u) for u in urls]):
                snapshot = report()
            self.assertEqual(coverage(owners, snapshot), (set(), set()))
            folder = Path(temp) / "review"
            folder.mkdir()
            (Path(temp) / "docs").mkdir()
            (folder / "LINK_REPORT.md").write_text(snapshot)
            target = Path(temp) / "docs/LINK_REPORT.md"
            with self.assertRaisesRegex(ValueError, "revision"):
                accept_report(folder, "wrong", target)
            self.assertFalse(target.exists())
            accept_report(folder, "abc123", target)
            self.assertEqual(target.read_text(), snapshot)
            (folder / "extra").write_text("unexpected")
            with self.assertRaisesRegex(ValueError, "Unexpected"):
                accept_report(folder, "abc123", target)
