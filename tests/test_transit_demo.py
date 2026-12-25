"""Run the tutorial against real records in a disposable, offline checkout."""
import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from fractions import Fraction
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class TransitDemo(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.repo = Path(temp.name)
        shutil.copytree(ROOT / "tools", self.repo / "tools", ignore=shutil.ignore_patterns("__pycache__"))
        shutil.copy(ROOT / "community.json", self.repo)
        topic = Path("problems/paper-check")
        entries = topic / "entries"
        (self.repo / entries).mkdir(parents=True)
        for name in ("paper-check", "transit-figure-9", "verify-0-transit-tss", "transit-tss-two-groups"):
            shutil.copy(ROOT / entries / (name + ".md"), self.repo / entries)
        claim = topic / "files/transit-tss-two-groups/claim.json"
        self.claim = self.repo / claim
        self.claim.parent.mkdir(parents=True)
        shutil.copy(ROOT / claim, self.claim)
        self.claim.with_name("bounds.py").write_text('raise RuntimeError("attachment executed")\n')

    def demo(self, *args, ok=True):
        r = subprocess.run([sys.executable, "-B", "tools/hub.py", "demo", *args],
                           cwd=self.repo, capture_output=True, encoding="utf-8")
        self.assertEqual(r.returncode, 0 if ok else 1, (r.stdout, r.stderr))
        self.assertNotIn("Traceback", r.stderr)
        return r.stdout

    def test_published_chain(self):
        before = self.claim.read_bytes()
        result = json.loads(self.demo("--json"))
        original, follow = result["original"], result["follow_up"]
        self.assertEqual(result["review"]["id"], "verify-0-transit-tss")
        self.assertEqual(original["id"], follow["method_id"])
        self.assertEqual(original["method_sha256"], follow["method_sha256"])
        self.assertEqual((original["cases"], original["detected"]), (9, 2))
        self.assertEqual((follow["cases"], follow["detected"]), (11, 7))
        self.assertEqual(Fraction(result["accuracy"]), Fraction(297062, 300000))
        self.assertEqual(Fraction(result["pooled"]), 1 - Fraction(2475, 150227) - Fraction(463, 149773))
        pairs = result["splits"]
        self.assertEqual(pairs["last-hit"]["p"], 58795)
        self.assertEqual(pairs["first-miss"]["p"], 58796)
        self.assertLess(Fraction(pairs["last-hit"]["mean"]), Fraction(39, 40))
        self.assertGreater(Fraction(pairs["first-miss"]["mean"]), Fraction(39, 40))
        self.assertIn("合并计算", self.demo("--lang", "zh"))
        self.assertIn("Synthetic splits", self.demo("--lang", "en"))
        self.assertEqual(self.claim.read_bytes(), before)
        self.assertFalse((self.repo / ".cache").exists())

    def test_refuse_unpinned_method(self):
        doc = json.loads(self.claim.read_bytes())
        del doc["method"]["sha256"]
        self.claim.write_text(json.dumps(doc), encoding="utf-8")
        self.assertIn("method.sha256", json.loads(self.demo("--json", ok=False))["error"])

    def test_reject_mixed_groups_even_when_each_table_passes(self):
        doc = json.loads(self.claim.read_bytes())
        rows = {case["name"]: case for case in doc["cases"]}
        # Swap both halves to keep positive and negative inputs disjoint.
        left, right = rows["last-hit-b"], rows["first-miss-b"]
        for key in ("inputs", "expected"):
            left[key], right[key] = right[key], left[key]
        self.claim.write_text(json.dumps(doc), encoding="utf-8")
        self.assertIn("last-hit", json.loads(self.demo("--json", ok=False))["error"])

    def test_reject_surviving_mutation(self):
        doc = json.loads(self.claim.read_bytes())
        doc["mutations"].append(dict(name="same-score", expression="1 - fn/(tp+fn) - fp/(tn+fp)"))
        self.claim.write_text(json.dumps(doc), encoding="utf-8")
        self.assertIn("replay transit-tss-two-groups", json.loads(self.demo("--json", ok=False))["error"])
