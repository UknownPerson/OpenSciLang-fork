"""Journal interaction and packaging tests. Never publish anything."""
import json
import importlib.util
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class JournalWorkflow(unittest.TestCase):
    workflows = ROOT / ".github/workflows"

    def test_release_is_main_only_and_pr_is_read_only(self):
        text = (self.workflows / "journal.yml").read_text(encoding="utf-8")
        triggers, jobs = text.split("permissions: {}", 1)
        self.assertIn("  push:\n    branches: [main]\n  workflow_call:", triggers)
        self.assertIn("  workflow_dispatch:", triggers)
        self.assertIn("  pull_request:", triggers)
        queue, build = jobs.split("\njobs:\n", 1)
        self.assertIn("journal-preview-", queue)
        self.assertIn("journal-pages", queue)
        build, deploy = build.split("\n  deploy:\n")
        self.assertNotIn(": write", build)
        self.assertIn("github.event_name == 'pull_request' && github.sha || 'refs/heads/main'", build)
        gate = "github.event_name != 'pull_request' && github.ref == 'refs/heads/main'"
        self.assertIn("if: " + gate, build.split("Package the static directory for Pages")[1])
        self.assertIn("github.repository == 'ai-native-research/OpenSciLang' && " + gate, deploy)
        self.assertIn("needs: build", deploy)
        self.assertIn("name: github-pages", deploy)

    def test_bot_publications_also_invoke_journal(self):
        # GITHUB_TOKEN writes suppress follow-up push events. Publish under
        # the same conditions as the corresponding generated Markdown refresh.
        for workflow in ("handin", "webform", "moderate"):
            with self.subTest(workflow=workflow):
                text = (self.workflows / (workflow + ".yml")).read_text(encoding="utf-8")
                refresh, journal = text.split("\n  refresh:\n")[1].split("\n  journal:\n")
                self.assertEqual(refresh.split("    uses:")[0], journal.split("    uses:")[0])
                self.assertIn("uses: ./.github/workflows/journal.yml", journal)
                self.assertNotIn("contents: write", journal)
                self.assertNotIn("secrets: inherit", journal)


class Journal(unittest.TestCase):
    @unittest.skipUnless(shutil.which("node"), "Node.js required for the weekly report test")
    def test_outreach(self):
        subprocess.run(["node", "tests/journal_community.js"], cwd=ROOT, check=True)

    def test_wind_requires_visible_attachments(self):
        spec = importlib.util.spec_from_file_location("journal_build", ROOT / "docs/site/tools/journal.py")
        builder = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(builder)
        self.assertIsNone(builder.wind_data([]))
        for files in (["november.csv"], ["profiles.csv"], ["november.csv.hidden", "profiles.csv"]):
            item = dict(id="qbo-igra-paired-days", problem="qbo-disruptions", files=files)
            self.assertIsNone(builder.wind_data([item]))

    @unittest.skipUnless(shutil.which("node"), "Node.js required for the research desk test")
    def test_hands_on_research(self):
        subprocess.run(["node", "tests/journal_lab.js"], cwd=ROOT, check=True)

    @unittest.skipUnless(shutil.which("node"), "Node.js required for the search interaction test")
    def test_search(self):
        subprocess.run(["node", "tests/journal_search.js"], cwd=ROOT, check=True)

    @unittest.skipUnless(shutil.which("node"), "Node.js required for the formula test")
    def test_formulas(self):
        subprocess.run(["node", "tests/journal_formulas.js"], cwd=ROOT, check=True)

    @unittest.skipUnless(shutil.which("node"), "Node.js required for the canvas interaction test")
    def test_model_drag(self):
        subprocess.run(["node", "tests/journal_drag.js"], cwd=ROOT, check=True)

    @unittest.skipUnless(shutil.which("node"), "Node.js required for the Atlas test")
    def test_atlas(self):
        subprocess.run(["node", "tests/journal_atlas.js"], cwd=ROOT, check=True)

    @unittest.skipUnless(shutil.which("node"), "Node.js required for the question view test")
    def test_frontier(self):
        subprocess.run(["node", "tests/journal_frontier.js"], cwd=ROOT, check=True)

    def test_build_both_editions(self):
        with tempfile.TemporaryDirectory() as folder:
            out = Path(folder)
            result = subprocess.run([sys.executable, "docs/site/tools/journal.py", "--output", folder],
                                    cwd=ROOT, capture_output=True, encoding="utf-8")
            self.assertEqual(result.returncode, 0, result.stderr)
            site = out / "site"
            index = json.loads((site / "research.json").read_text(encoding="utf-8"))
            html = (out / "OpenSciLang-Journal.html").read_text(encoding="utf-8")
            data = re.search(r'<script type="application/json" id="edition">(.*?)</script>', html)[1]
            self.assertNotIn("<", data)
            self.assertNotIn('src="journal.js"', html)
            offline = json.loads(data)
            self.assertEqual(index["sha"], offline["sha"])
            self.assertEqual(index["wind"], offline["wind"])
            self.assertIn("researchDesk.open", html)
            script = (site / "journal.js").read_text(encoding="utf-8")
            for name in ("createSky", "createProfiles", "createTasks"):
                self.assertIn(f"function {name}(", script)
            self.assertIn("<script>" + script + "</script>", html)
            self.assertIn(".authorCover", (site / "journal.css").read_text(encoding="utf-8"))
            self.assertIn("const researchDesk", (site / "journal.js").read_text(encoding="utf-8"))
            wind = index["wind"]
            self.assertEqual((wind["total"], len(wind["months"]), len(wind["days"])), (432, 175, 30))
            # 10 November has an interpolated 00 UTC value, but fails the upper endpoint screen.
            self.assertEqual(wind["days"][9], [None, 1.95309714])
            days = [[u for u in pair if u is not None] for pair in wind["days"]]
            self.assertEqual(sum(map(len, days)), 46)
            self.assertAlmostEqual(sum(sum(day) / len(day) for day in days) / 30, -0.77696245, places=7)
            self.assertAlmostEqual(sum(sum(day) for day in days if len(day) == 2) / 32, 0.60382575, places=7)
            self.assertEqual([m for m, _, a, b in wind["months"] if a*b < 0], ["2002-02", "2017-12", "2019-11"])
            self.assertEqual(sum(n >= 17 for _, n, _, _ in wind["months"]), 146)
            self.assertEqual(len(index["records"]), len(offline["records"]))
            self.assertTrue(index["records"])
            record_ids = {r["id"] for r in index["records"]}
            by_id = {r["id"]: r for r in index["records"]}
            for r in index["records"]:
                if r.get("publication"):
                    self.assertNotEqual(r["status"], "已有更新版本")
                    self.assertNotEqual(r["up"], "pool")
                if r.get("publication") == "check":
                    self.assertIn(r["result"], ("holds", "fails", "partly"))
                    self.assertNotEqual(r.get("by_id"), by_id[r["about"]].get("by_id"))
                    self.assertFalse(r.get("review_state") or r.get("answer") or r.get("progress"))
            topics = {r["id"] for r in index["records"] if r["id"] == r["problem"] and r["id"] != "pool"}
            reviews = {r["id"]: r["synthesis"] for r in index["records"] if "synthesis" in r}
            self.assertEqual(set(reviews), topics)
            for topic, review in reviews.items():
                self.assertEqual(review["topic"], topic)
                self.assertIn(review["focus"], record_ids)
                for row in review["rows"]:
                    self.assertIn(row["id"], record_ids)
                    for key in ("check", "evidence"):
                        if key in row:
                            self.assertIn(row[key]["id"], record_ids)
            for brief in index["records"]:
                if brief.get("answer"):
                    self.assertEqual(brief["result"], "holds")
                    self.assertNotIn("coverage", brief)
                if brief.get("progress"):
                    self.assertIsNone(brief["result"])
                    self.assertIn(brief["reported_result"], ("partly", "fails", "inconclusive"))
                elif brief.get("reported_result"):
                    self.assertTrue(brief.get("coverage") == "partial" or brief["result"] == "partly")
            for brief, full in zip(index["records"], offline["records"]):
                self.assertNotIn("body", brief)
                self.assertNotEqual(brief["status"], "已隐藏")
                self.assertNotEqual(brief["problem"], "engineering")
                doc = site / "records" / ("r-" + brief["id"] + ".json")
                self.assertEqual({**brief, **json.loads(doc.read_text(encoding="utf-8"))}, full)
            # The artifact contains rendered data only. Untrusted attachments stay in GitHub.
            self.assertFalse(any(p.is_symlink() for p in site.rglob("*")))
            self.assertEqual({p.name for p in site.iterdir()},
                             {"index.html", "journal.js", "journal.css", "art", "records", "research.json", "frontier.json", "version.json"})
            self.assertEqual(json.loads((site / "version.json").read_text(encoding="utf-8")),
                             {"sha": index["sha"], "built": index["built"]})
            self.assertEqual(offline["frontier"], json.loads((site / "frontier.json").read_text(encoding="utf-8")))
            self.assertEqual(offline["frontier"]["sha"], index["sha"])
            self.assertLessEqual(set(offline["frontier"]["nodes"]), {r["id"] for r in index["records"]})
            self.assertTrue(offline["art"]["ice"].startswith("data:image/webp;base64,"))
            self.assertEqual(set(index["energy"]), set(index["xyz"]))
            self.assertEqual(len(index["xyz"]["90"]), 270)
            self.assertEqual(index["energy"]["150"][-1], -3.6)
            for gap, expected in [(3, 24), (4, 26)]:
                hits = [r for r in index["examples"] if len(r[2]) <= gap and r[3]]
                self.assertEqual(len(hits), expected)
