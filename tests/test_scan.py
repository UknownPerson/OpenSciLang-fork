"""测试自动检查的调度：检查哪些 PR，以及如何标记结果。不访问网络。"""
import os, re, subprocess, sys, tempfile, unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / ".github" / "scripts"))
import scan  # noqa: E402
import submission

A, B = "a" * 40, "b" * 40


def pr(n, sha, draft=False):
    return {"number": n, "draft": draft, "head": {"sha": sha}, "user": {"login": "someone"},
            "base": {"ref": "main"}, "state": "open", "title": "配置 GitHub Actions"}


def status(state, name=scan.NAME, description=""):
    return {"creator": {"login": submission.BOT}, "context": name, "state": state, "description": description}


class Scan(unittest.TestCase):
    def run_main(self, prs, marks, look, target="", comment_at=""):
        posted = []
        out = tempfile.NamedTemporaryFile("r", suffix=".txt", delete=False)
        self.addCleanup(os.unlink, out.name)
        self.addCleanup(out.close)
        pages = lambda path: prs if "/pulls?" in path else marks.get(path.split("/")[-2], [])
        pulls = {p["number"]: p for p in prs}
        with mock.patch.object(scan, "pull", pulls.__getitem__), mock.patch.object(scan, "say") as self.say, \
                mock.patch.object(scan, "reconcile"), mock.patch.object(scan, "print", create=True), \
                mock.patch.multiple(scan, RETRY_PR=target, COMMENT_AT=comment_at), \
                mock.patch.object(scan, "pages", pages), mock.patch.object(scan, "look", look), \
                mock.patch.object(scan, "api", lambda p, m="GET", **b: posted.append((p.split("/")[-1], b["state"]))), \
                mock.patch.object(scan.os, "environ", {**os.environ, "GITHUB_OUTPUT": out.name}):
            scan.main()
        return posted, out.read()

    def test_only_new_versions(self):
        marks = {A: [status("success", "自动检查")]}
        posted, out = self.run_main([pr(1, A), pr(2, B), pr(3, "c" * 40, draft=True)], marks, lambda p: ("success", "x"))
        self.assertEqual(posted, [(B, "success")])
        self.assertIn("merged=true", out)

    def test_one_broken_does_not_stop_the_rest(self):
        def look(p):
            if p["number"] == 1:
                raise subprocess.TimeoutExpired("x", 1)
            return "failure", "x"
        posted, out = self.run_main([pr(1, A), pr(2, B)], {}, look)
        self.assertEqual(posted, [(A, "error"), (B, "failure")])
        self.assertIn(A, self.say.call_args.args[1])
        self.assertIn("下次扫描", self.say.call_args.args[1])
        self.assertNotIn("/retry", self.say.call_args.args[1])
        self.assertEqual(out, "")

    def test_result_codes(self):
        for code, want in [(0, "success"), (3, "failure"), (4, "pending"), (6, "pending"), (1, None)]:
            with mock.patch.object(scan, "git", lambda *a: mock.Mock(returncode=0, stdout=A)), \
                    mock.patch.object(scan.subprocess, "run", lambda *a, **k: mock.Mock(returncode=code)):
                got = scan.look(pr(1, A))
            self.assertEqual(got and got[0], want)
            if code == 6:
                self.assertEqual(got, scan.DENIED)

    def test_denied_merge_waits_for_a_maintainer(self):
        for changed in (True, False):
            with mock.patch.object(scan, "git", return_value=mock.Mock(returncode=int(changed))) as git:
                posted, out = self.run_main([pr(109, A), pr(110, B)], {},
                                            lambda p: scan.DENIED if p["number"] == 109 else scan.PASSED)
                self.assertEqual(posted, [(A, "pending"), (B, "success")])
                self.assertEqual(out, "merged=true\n")
                git.assert_called_once_with("diff", "--quiet", "--no-ext-diff", "--no-textconv", "HEAD", A,
                                            "--", ".github/workflows")
                self.say.assert_called_once()
                text = self.say.call_args.args[1]
                self.assertIn(f"{A} pending", text)
                self.assertIn("投稿检查已通过", text)
                self.assertIn("403", text)
                self.assertEqual("变基" in text, changed)
                for term in ("git status", "git rev-parse HEAD", "git fetch upstream main",
                             "git rebase upstream/main", "git rebase --abort", "tools/hub.py submit"):
                    self.assertEqual(term in text, changed)
                self.assertNotIn("/retry", text)
        for target in ("", "109"):
            posted, out = self.run_main([pr(109, A)], {A: [status("pending", description=submission.MERGE_DENIED)]},
                                        lambda p: self.fail("pending PR retried"), target)
            self.assertEqual((posted, out), ([], ""))

    def test_permission_retry_explains_without_rechecking(self):
        for desc in (submission.WORKFLOW_DIFF, submission.MERGE_DENIED, scan.HUMAN[1]):
            marks = {A: [dict(status("pending", description=desc), created_at="2026-01-01T00:01:00Z")]}
            for minute in ("00", "02"):
                posted, out = self.run_main([pr(109, A)], marks, lambda p: self.fail("pending PR retried"),
                                            "109", f"2026-01-01T00:{minute}:00Z")
                self.assertEqual((posted, out), ([], ""))
                if minute == "00" or desc == scan.HUMAN[1]:
                    self.say.assert_not_called()
                    continue
                self.say.assert_called_once()
                text = self.say.call_args.args[1]
                self.assertIn("未重新运行", text)
                self.assertEqual("同步原投稿分支" in text, desc == submission.WORKFLOW_DIFF)

    def test_manual_retry_after_three_errors_no_longer_silent(self):
        for previous in (3, 5):
            with mock.patch.dict(os.environ, GITHUB_RUN_ID="12345"):
                posted, out = self.run_main([pr(109, A)], {A: [status("error")] * previous},
                                            lambda p: None, "109", "2026-01-01T00:02:00Z")
            self.assertEqual((posted, out), ([(A, "error")], ""))
            self.say.assert_called_once()
            self.assertIn("已按请求重新检查", self.say.call_args.args[1])
            self.assertIn("/actions/runs/12345", self.say.call_args.args[1])

    def test_workflow_mismatch_recorded_even_if_comment_fails(self):
        with mock.patch.object(scan, "git", return_value=mock.Mock(returncode=1)), \
                mock.patch.object(scan, "say", side_effect=RuntimeError("comments unavailable")), \
                mock.patch.object(scan, "print", create=True):
            self.assertEqual(scan.merge_denied(109, A), ("pending", submission.WORKFLOW_DIFF))

    def test_denial_after_remote_changes(self):
        for current, want in [(pr(1, B), scan.STALE), (pr(1, A, draft=True), scan.STALE),
                              (dict(pr(1, A), state="closed"), scan.STALE),
                              (dict(pr(1, A), merged=True), scan.PASSED)]:
            with mock.patch.object(scan, "pull", return_value=current), mock.patch.object(scan, "say") as say:
                self.assertEqual(scan.interrupted(pr(1, A), 1, denied=True), want)
                say.assert_not_called()

    def test_failed_permission_notice_preserves_status(self):
        with mock.patch.object(scan, "pull", return_value=dict(pr(1, A), title="Audit report")), \
                mock.patch.object(scan, "git", side_effect=subprocess.TimeoutExpired("git", 1)), \
                mock.patch.object(scan, "say", side_effect=RuntimeError("no comments")) as say, \
                mock.patch.object(scan, "print", create=True):
            self.assertEqual(scan.interrupted(pr(1, A), 1, denied=True), scan.DENIED)
            self.assertIn("Submission checks passed", say.call_args.args[1])

    def test_retry_only_target(self):
        for state in ("failure", "pending", "success"):
            marks = {A: [status("failure")], B: [status(state)]}
            posted, _ = self.run_main([pr(1, A), pr(2, B)], marks, lambda p: scan.HUMAN, "2")
            self.assertEqual(posted, [(B, "pending")] if state == "failure" else [])

    def test_transient_retry_limit(self):
        for count in range(1, 4):
            posted, _ = self.run_main([pr(1, A)], {A: [status("error")] * count}, lambda p: None)
            self.assertEqual(posted, [(A, "error")] if count < 3 else [])
            if count == 2:
                self.assertIn("停止", self.say.call_args.args[1])
                self.assertIn("/retry", self.say.call_args.args[1])
            else:
                self.say.assert_not_called()
        posted, _ = self.run_main([pr(1, A)], {A: [status("error")] * 3}, lambda p: scan.PASSED, "1")
        self.assertEqual(posted, [(A, "success")])

    def test_retry_must_be_newer_than_check(self):
        marks = {A: [dict(status("failure"), created_at="2026-01-01T00:01:00Z")]}
        for minute, expected in (("00", []), ("01", []), ("02", [(A, "success")])):
            posted, _ = self.run_main([pr(1, A)], marks, lambda p: scan.PASSED, "1", f"2026-01-01T00:{minute}:00Z")
            self.assertEqual(posted, expected)

    def test_closed_event_reloads_pr(self):
        with mock.patch.object(scan.os, "environ", {"ARRIVAL": "PR #4 closed"}), \
                mock.patch.object(scan, "api", return_value=pr(4, A)) as api, mock.patch.object(scan, "record") as record:
            scan.main()
            api.assert_called_once_with(f"repos/{scan.REPO}/pulls/4")
            record.assert_not_called()  # 排队期间已重新打开

    def test_schedule_recovers_missed_closure(self):
        closed = dict(pr(1, A), state="closed", merged_at="2026-01-01")
        with mock.patch.object(scan.os, "environ", {"GITHUB_EVENT_NAME": "schedule"}), \
                mock.patch.object(scan, "api", return_value=[closed]), mock.patch.object(scan, "record") as record, \
                mock.patch.object(scan, "history", return_value=[status("pending", "自动检查")]):
            scan.reconcile(set())
            self.assertEqual(record.call_args.args[:2], (A, "success"))

    def test_close_and_reopen(self):
        closed = dict(pr(1, A), state="closed", merged_at="2026-01-01")
        with mock.patch.object(scan, "history", return_value=[status("pending")]) as prior, \
                mock.patch.object(scan, "record") as record:
            scan.sync_closed(pr(1, A))
            record.assert_not_called()
            scan.sync_closed(closed, set())
            self.assertEqual(record.call_args.args[:2], (A, "success"))
            prior.return_value = [status("success"), status("pending")]
            scan.sync_closed(closed, set())
            record.assert_called_once()
            prior.return_value = [status("pending")]
            scan.sync_closed(dict(closed, merged_at=None), set())
            record.assert_called_with(A, "failure", scan.CLOSED, number=1)
        posted, _ = self.run_main([pr(1, A)], {A: [status("failure", description=scan.CLOSED)]}, lambda p: scan.HUMAN)
        self.assertEqual(posted, [(A, "pending")])

    def test_same_head_on_different_pulls(self):
        url = f"https://github.com/{scan.REPO}/pull/"
        old = dict(pr(1, A), state="closed", html_url=url + "1", closed_at="2026-01-01T00:00:00Z")
        new = dict(pr(2, A), html_url=url + "2", created_at="2026-01-02T00:00:00Z")
        one = dict(status("pending"), target_url=old["html_url"])
        two = dict(status("pending"), target_url=new["html_url"])
        legacy = dict(status("pending"), created_at="2026-01-03T00:00:00Z")
        with mock.patch.object(scan, "history", return_value=[two, one]) as history, \
                mock.patch.object(scan, "record") as record:
            scan.sync_closed(old)
            # 较新的 PR 关闭，另一条相同 SHA 的 PR 仍开放。事件和定时补偿均不能写失败。
            later = dict(new, state="closed")
            scan.sync_closed(later, {A})
            with mock.patch.object(scan, "pages", return_value=[pr(3, A)]):
                scan.sync_closed(later)
            history.return_value = [legacy]
            scan.sync_closed(old)
            record.assert_not_called()
        self.assertEqual(self.run_main([new], {A: [one]}, lambda p: scan.HUMAN)[0], [(A, "pending")])
        self.assertEqual(self.run_main([new], {A: [two, one]}, lambda p: scan.HUMAN)[0], [])
        with mock.patch.object(scan, "api") as api:
            scan.record(A, *scan.HUMAN, number=2)
            self.assertEqual(api.call_args.kwargs["target_url"], new["html_url"])

    def test_stale_main_never_reaches_checker(self):
        with mock.patch.object(scan, "git", return_value=mock.Mock(returncode=1)) as git, \
                mock.patch.object(scan.subprocess, "run") as run:
            self.assertIsNone(scan.look(pr(2, B)))
            git.assert_called_once_with("pull", "-q", "--ff-only", "origin", "main")
            run.assert_not_called()

    def test_interruption_after_merge(self):
        with mock.patch.object(scan, "api", return_value=dict(pr(1, A), merged=True)) as api:
            self.assertEqual(scan.interrupted(pr(1, A), 1), scan.PASSED)
            api.return_value = pr(1, B)
            self.assertEqual(scan.interrupted(pr(1, A), 1), scan.STALE)

    def test_branch_updated_during_fetch(self):
        with mock.patch.object(scan, "git", return_value=mock.Mock(returncode=0, stdout=B)), \
                mock.patch.object(scan.subprocess, "run") as run:
            self.assertEqual(scan.look(pr(1, A)), scan.STALE)
            run.assert_not_called()

    def test_check_triggers(self):
        arrive = (ROOT / ".github/workflows/arrive.yml").read_text(encoding="utf-8")
        events = re.search(r"types: \[([^\]]+)\]", arrive)[1].split(", ")
        self.assertIn("opened", events)
        self.assertIn("synchronize", events)
        workflow = (ROOT / ".github/workflows/handin.yml").read_text(encoding="utf-8")
        self.assertIn("github.event.comment.body == '/retry'", workflow)
        self.assertIn("github.event.issue.state == 'open'", workflow)
        self.assertIn("github.event.comment.user.type == 'User'", workflow)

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
