"""测试自动检查的调度：检查哪些 PR，以及如何标记结果。不访问网络。"""
import os, re, subprocess, sys, tempfile, unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / ".github" / "scripts"))
import scan  # noqa: E402

A, B = "a" * 40, "b" * 40


def pr(n, sha, draft=False):
    return {"number": n, "draft": draft, "head": {"sha": sha}, "user": {"login": "someone"}}


class Scan(unittest.TestCase):
    def run_main(self, prs, marks, look):
        posted = []
        out = tempfile.NamedTemporaryFile("r", suffix=".txt", delete=False)
        self.addCleanup(os.unlink, out.name)
        self.addCleanup(out.close)
        pages = lambda path: prs if "/pulls?" in path else marks.get(path.split("/")[-2], [])
        with mock.patch.object(scan, "pages", pages), mock.patch.object(scan, "look", look), \
                mock.patch.object(scan, "api", lambda p, m="GET", **b: posted.append((p.split("/")[-1], b["state"]))), \
                mock.patch.object(scan.os, "environ", {**os.environ, "GITHUB_OUTPUT": out.name}):
            scan.main()
        return posted, out.read()

    def test_only_new_versions(self):
        marks = {A: [{"context": "自动检查"}]}
        posted, out = self.run_main([pr(1, A), pr(2, B), pr(3, "c" * 40, draft=True)], marks, lambda p: ("success", "x"))
        self.assertEqual(posted, [(B, "success")])
        self.assertIn("merged=true", out)

    def test_one_broken_does_not_stop_the_rest(self):
        def look(p):
            if p["number"] == 1:
                raise subprocess.TimeoutExpired("x", 1)
            return "failure", "x"
        posted, out = self.run_main([pr(1, A), pr(2, B)], {}, look)
        self.assertEqual(posted, [(B, "failure")])  # 检查中断时不标记，下次重新检查
        self.assertEqual(out, "")

    def test_result_codes(self):
        for code, want in [(0, "success"), (3, "failure"), (4, "pending"), (1, None)]:
            with mock.patch.object(scan, "git", lambda *a: mock.Mock(returncode=0)), \
                    mock.patch.object(scan.subprocess, "run", lambda *a, **k: mock.Mock(returncode=code)):
                got = scan.look(pr(1, A))
            self.assertEqual(got and got[0], want)

    def test_never_runs_pr_code(self):
        """工作流只能运行 main 上的程序。"""
        text = (ROOT / ".github/workflows/handin.yml").read_text(encoding="utf-8")
        code = "\n".join(line.split("#")[0] for line in text.splitlines())
        self.assertNotIn("pull_request_target", code)
        self.assertNotIn("head.sha", code)
        self.assertIn("ref: main", code)
        name = re.search("^name: (.+)$", (ROOT / ".github/workflows/arrive.yml").read_text(encoding="utf-8"), re.M)[1]
        self.assertIn(f"workflows: [{name}]", code)


if __name__ == "__main__":
    unittest.main()
