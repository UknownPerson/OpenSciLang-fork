"""独立的合成记录，用 CLI 检查命题、方法复用、去重、复算和页面。"""
import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


class ScienceFlow(unittest.TestCase):
    def invoke(self, *args, ok=True):
        result = subprocess.run(args, cwd=self.repo, encoding="utf-8", capture_output=True)
        self.assertEqual(result.returncode == 0, ok, (args, result.stdout, result.stderr))
        return result.stdout

    def hub(self, *args, **kwargs):
        return self.invoke(sys.executable, "tools/hub.py", *args, **kwargs)

    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.repo = Path(temp.name)
        shutil.copytree(ROOT / "tools", self.repo / "tools", ignore=shutil.ignore_patterns("__pycache__"))
        shutil.copy(ROOT / "community.json", self.repo)
        (self.repo / "zh").mkdir()
        for name in ("README.md", "zh/README.md"):
            shutil.copy(ROOT / name, self.repo / name)
        self.folder = self.repo / "problems/sample"
        self.entries = self.folder / "entries"
        self.entries.mkdir(parents=True)
        self.record("sample")
        self.record("five-specimen-average")
        self.invoke("git", "init", "-q", "-b", "main")
        self.invoke("git", "config", "user.name", "tester")
        self.invoke("git", "config", "user.email", "tester@users.noreply.github.com")
        self.invoke("git", "config", "hub.login", "tester")
        self.invoke("git", "add", ".")
        self.invoke("git", "commit", "-qm", "base")
        self.invoke("git", "update-ref", "refs/remotes/upstream/main", "HEAD")

    def record(self, name, uses=""):
        path = self.entries / (name + ".md")
        path.write_text(f"""---
by: tester
ai: none
decided: human
at: 20250101-000000
from: {'' if name == 'sample' else 'sample'}
uses: [{uses}]
---

# Record {name}

## Method
Synthetic example.

## Evidence
Input and controls.

## Uncertainties
No empirical claim.
""", encoding="utf-8")
        return self.folder / "files" / name / "claim.json"

    def test_reuse(self):
        ref = "five-specimen-average"
        path = self.record("new")
        self.hub("claim", "new", "--reuse", ref)
        doc = json.loads(path.read_bytes())
        self.assertEqual(doc["method"]["ref"], ref)
        pin = doc["method"]["sha256"]
        self.assertEqual(set(doc["cases"][0]["inputs"]), {"s", "n", "m"})
        self.hub("claim", "new", ok=False)
        self.assertIn("claim.json", self.hub("check", ok=False))
        original = json.loads(self.hub("claim", ref, "--show"))
        doc = original["claim"]
        self.assertEqual(pin, original["method_sha256"])
        doc["method"] = {"ref": ref, "sha256": pin}
        doc["cases"] = [
            dict(name="valid", kind="positive", inputs=dict(s=10, m=5, n=2), expected=True),
            dict(name="invalid-mean", kind="negative", inputs=dict(s=13, m=5, n=2), expected=False)]
        doc["mutations"] = [dict(name="wider", expression="abs(s - n*m) <= 2*n")]
        path.write_text(json.dumps(doc), encoding="utf-8")
        self.assertIn("uses", self.hub("check", ok=False))
        self.record("new", ref)
        self.hub("check")
        wrong = dict(doc, method={"ref": ref, "sha256": "f" * 64})
        path.write_text(json.dumps(wrong), encoding="utf-8")
        self.assertIn("method.sha256", self.hub("check", ok=False))
        path.write_text(json.dumps(doc), encoding="utf-8")
        report = json.loads(self.hub("replay", "new", "--strict", "--json"))
        self.assertEqual(report["method_sha256"], original["method_sha256"])
        self.assertNotEqual(report["claim_sha256"], original["claim_sha256"])
        self.assertEqual(report["mutations"][0]["detected_by"], ["invalid-mean"])
        auto = json.loads(self.hub("replay", "new", "--auto-mutate", "--json"))
        self.assertEqual(auto["claim_sha256"], report["claim_sha256"])
        self.assertEqual(auto["method_sha256"], report["method_sha256"])
        self.assertEqual(auto["mutations"][0], report["mutations"][0])
        self.assertGreater(auto["summary"]["generated"], 0)
        self.assertTrue(all(m["generated"] for m in auto["mutations"][1:]))
        self.assertEqual(json.loads(path.read_bytes()), doc)
        methods = json.loads(self.hub("methods", "rounded", "--json"))
        self.assertEqual(methods["methods"][0]["reused_by"], ["new"])
        self.invoke(sys.executable, "tools/build.py")
        for suffix in (".md", ".zh.md"):
            source = (self.folder / "pages" / (ref + suffix)).read_text(encoding="utf-8")
            page = (self.folder / "pages" / ("new" + suffix)).read_text(encoding="utf-8")
            self.assertIn("](new" + suffix + ")", source)
            self.assertIn("replay new", page)
        doc["mutations"][0]["expression"] = "abs(s - n*m) <= n"
        path.write_text(json.dumps(doc), encoding="utf-8")
        self.hub("replay", "new")
        report = json.loads(self.hub("replay", "new", "--strict", "--json", ok=False))
        self.assertFalse(report["passed"])
        self.assertEqual(report["summary"]["survived"], 1)

    def test_untrusted_pull_request(self):
        # 只读提交对象验证，工作目录仍然在原分支，无新文件可读。
        self.invoke("git", "switch", "-qc", "submission")
        path = self.record("new")
        path.parent.mkdir(parents=True)
        path.write_bytes(b"\xff")
        self.invoke("git", "add", ".")
        self.invoke("git", "commit", "-qm", "bad attachment")
        self.invoke("git", "switch", "-q", "main")
        self.assertFalse(path.exists())
        result = json.loads(self.hub("check", "--base", "main", "--head", "submission", "--json"))
        self.assertTrue(any("claim.json" in e and "UTF-8" in e for e in result["errors"]))

    def test_review_uses_published_definition(self):
        ref = "five-specimen-average"
        path = self.record("review", ref)
        entry = self.entries / "review.md"
        text = entry.read_text(encoding="utf-8").replace("uses:", f"about: {ref}\nresult: holds\nredid: test cases\nuses:")
        entry.write_text(text, encoding="utf-8")
        original = json.loads(self.hub("claim", ref, "--show"))
        doc = original["claim"]
        doc["method"] = dict(ref=ref, sha256=original["method_sha256"])
        path.parent.mkdir(parents=True)
        path.write_text(json.dumps(doc), encoding="utf-8")
        self.invoke("git", "add", ".")
        self.invoke("git", "commit", "-qm", "reused")
        # Working tree edits to the example cannot influence the check of a submitted commit.
        (self.repo / original["path"]).write_text("{}", encoding="utf-8")
        result = json.loads(self.hub("check", "--head", "HEAD", "--json"))
        self.assertEqual(result["errors"], [])
        self.assertTrue(any("independent evidence" in h for h in result["human"]))
        self.assertIn("claim.json", self.hub("check", ok=False))

    def test_statement(self):
        self.hub("claim", "sample", ok=False)
        self.assertFalse((self.folder / "files/sample/claim.json").exists())
        path = self.record("new")
        self.hub("claim", "new", "--statement-only")
        self.assertNotIn("method", json.loads(path.read_bytes()))
        doc = dict(version=1, statement="A testable claim",
                   source=dict(url="https://example.org", locator="Table 1", version="1"),
                   assumptions=["Same units"], falsifier="An incompatible row",
                   limitations=["No experimental data"])
        path.write_text(json.dumps(doc), encoding="utf-8")
        self.hub("check")
        self.assertEqual(json.loads(self.hub("claim", "new", "--show"))["claim"], doc)
        self.assertIn("error", json.loads(self.hub("replay", "new", "--json", ok=False)))
        self.assertFalse(json.loads(self.hub("methods", "new", "--json"))["methods"])
