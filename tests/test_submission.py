"""Bot 的语言、提交版本和页面更新，不访问 GitHub。"""
import io, subprocess, sys, unittest
from contextlib import redirect_stdout
from pathlib import Path
from types import SimpleNamespace
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / ".github/scripts"))
import common, handin, hub, lib, refresh, submission  # noqa: E402

A, B = "a" * 40, "b" * 40


class Replies(unittest.TestCase):
    def test_only_conclusive_permission_errors_during_merge_are_pending(self):
        pr = dict(state="open", draft=False, base={"ref": "main"}, head={"sha": A}, title="Audit")
        denied = RuntimeError("gh: Resource not accessible by integration (HTTP 403)")
        with mock.patch.object(handin, "api") as api, mock.patch.object(handin, "say") as say, \
                mock.patch.object(handin.checker, "run", return_value={"errors": [], "human": [], "added": []}):
            api.side_effect = [pr, denied]
            with self.assertRaises(SystemExit) as result:
                handin.main(109, A, "ann")
            self.assertEqual(result.exception.code, handin.DENIED)
            self.assertEqual(api.call_args.args, (f"repos/{handin.REPO}/pulls/109/merge", "PUT"))
            self.assertEqual(api.call_args.kwargs["sha"], A)
            say.assert_not_called()
            for failures in ([denied], [pr, RuntimeError("gh: secondary rate limit (HTTP 403)")],
                             [pr, RuntimeError("gh: Server Error (HTTP 503)")]):
                api.side_effect = failures
                with self.assertRaises(RuntimeError):
                    handin.main(109, A, "ann")

    def test_submit_opens_or_updates_without_commenting(self):
        result = dict(errors=[], human=[], warns=[], added=[{"id": "example"}])
        for existing in ("", "42"):
            with self.subTest(existing=existing), mock.patch.object(hub.checker, "run", return_value=result), \
                    mock.patch.object(hub, "world"), mock.patch.object(hub, "sh") as sh, \
                    mock.patch.object(hub, "api", return_value={"number": 42}) as api, redirect_stdout(io.StringIO()) as out:
                sh.side_effect = lambda *args, **kwargs: existing if args[-1] == "branch.test.hubpr" else "test"
                hub.cmd_submit(SimpleNamespace(title="Example"))
                self.assertIn(f"https://github.com/{hub.UP}/pull/42", out.getvalue())
                self.assertTrue(any(c.args[:2] == ("git", "push") for c in sh.call_args_list))
                if existing:
                    api.assert_not_called()
                else:
                    sh.assert_any_call("git", "config", "--local", "branch.test.hubpr", "42")
                    api.assert_called_once_with(f"repos/{hub.UP}/pulls", "POST", title="Example",
                                                head="test:test", base="main", body="- `example`")

    def test_review_comment_roundtrip(self):
        pr = dict(state="open", draft=False, base={"ref": "main"}, head={"sha": A}, title="Update GitHub Actions 配置")
        with mock.patch.object(handin, "api", return_value=pr) as api, mock.patch.object(handin, "say") as say, \
                mock.patch.object(handin.checker, "run", return_value={"errors": [], "human": ["review"]}) as run:
            with self.assertRaises(SystemExit) as stale:
                handin.main(1, B, "ann")
            self.assertEqual(stale.exception.code, handin.STALE)
            run.assert_not_called()
            with self.assertRaises(SystemExit) as human:
                handin.main(1, A, "ann")
            self.assertEqual(human.exception.code, handin.HUMAN)
            run.assert_called_once_with("HEAD", A, "ann")
            self.assertEqual(api.call_count, 2)  # 只读取 PR，不合并
            comment = {"user": {"login": submission.BOT}, "body": say.call_args.args[1]}
            self.assertIn("需要维护者审核", submission.latest_message([comment], A, "pending"))
            self.assertFalse(submission.latest_message([comment], B, "pending"))

    def test_language(self):
        for text in ["Update GitHub Actions 配置", "更新 GitHub Actions workflow 配置", "修复 GitHub Actions",
                     "验证 Riemann Hypothesis", "配置 CI", "配置 `workflow.yml`", "研究用法"]:
            self.assertEqual(common.reply_language(text), "zh", text)
        for text in ["Update GitHub Actions", 'Interpret "甲骨文"', "Compare the usage of 甲 in the corpus",
                     "A new interpretation of 「王大勝」", "日本語の研究", "한국어 研究", "123456"]:
            self.assertEqual(common.reply_language(text), "en", text)
        self.assertEqual(lib.language("配置 GitHub Actions"), "en")  # 记录和页面的原规则不变

    def result(self, state, comments, description=""):
        status = dict(creator=dict(login=submission.BOT), state=state, context=submission.NAME, description=description)
        def api(path):
            if path.endswith("/pulls/1"):
                return {"state": "open", "head": {"sha": B}}
            if "/statuses?" in path:
                self.assertIn(f"/commits/{B}/", path)
                return [status] if state else []
            self.assertIn("/issues/1/comments?", path)
            start = (int(path.split("=")[-1]) - 1) * 100
            return comments[start:start + 100]
        buf = io.StringIO()
        with mock.patch.object(hub, "api", api), mock.patch.object(hub, "sh", return_value="test"), redirect_stdout(buf):
            hub.cmd_result(SimpleNamespace(id=1))
        return buf.getvalue()

    def test_permission_denied_without_comment(self):
        text = self.result("pending", [], submission.MERGE_DENIED)
        self.assertIn("403", text)
        self.assertNotIn("/retry", text)
        self.assertNotIn("hub.py submit", text)

    def test_workflow_difference_guides_only_the_current_submission(self):
        self.addCleanup(lib.use, lib.tr("zh", "en"))
        for lang, guide in (("zh", "zh/CONTRIBUTING.md#自动合并遇到-403"), ("en", "CONTRIBUTING.md#merge-denied-with-403")):
            lib.use(lang)
            text = self.result("pending", [], submission.WORKFLOW_DIFF)
            for term in (guide, "PR #1", B, "git rev-parse HEAD", "git rebase --abort"):
                self.assertIn(term, text)
            self.assertLess(text.index("git fetch upstream main"), text.index("git rebase upstream/main"))
            self.assertLess(text.index("tools/hub.py check"), text.index("tools/hub.py submit"))
            self.assertNotIn("--force", text)
            self.assertNotIn("/retry", text)
            self.assertNotIn("git rebase", self.result("pending", [], submission.MERGE_DENIED))

    def test_result_uses_only_current_version(self):
        def comment(sha, text, account=submission.BOT, state="pending"):
            return {"user": {"login": account}, "body": submission.message(sha, state, text)}
        old = comment(A, "previous")
        self.assertNotIn("previous", self.result(None, [old]))
        self.assertNotIn("previous", self.result("pending", [old]))
        comments = [old] * 100 + [comment(B, "current"), comment(B, "other", "other[bot]"),
                                  comment(B, "outdated", state="error"), old]
        result = self.result("pending", comments)
        self.assertIn("current", result)
        for word in ("other", "outdated", "previous", "hub.py submit"):
            self.assertNotIn(word, result)


class Refresh(unittest.TestCase):
    def setUp(self):
        quiet = mock.patch.object(refresh, "print", create=True)
        quiet.start()
        self.addCleanup(quiet.stop)

    def test_racing_pushes_rebuild_from_new_head(self):
        calls = []
        pushes = iter([1, 1, 1, 0])
        def run(args, **kwargs):
            calls.append(args)
            code = next(pushes) if args[1] == "push" else int(args[1] == "diff")
            return subprocess.CompletedProcess(args, code)
        with mock.patch.object(refresh.subprocess, "run", run), mock.patch.object(refresh.time, "sleep") as sleep:
            refresh.main()
        self.assertEqual([cmd[1] for cmd in calls], ["fetch", "switch", "tools/build.py", "add", "diff", "commit", "push"] * 4)
        self.assertEqual(sleep.call_args_list, [mock.call(2), mock.call(4), mock.call(8)])
        for cmd in calls:
            if cmd[1] == "push":
                self.assertEqual(cmd[-1], "HEAD:main")
                self.assertNotIn("--force", cmd)

    def test_no_change_or_build_error(self):
        with mock.patch.object(refresh, "git", return_value=0) as git, mock.patch.object(refresh.subprocess, "run") as build:
            refresh.main()
            self.assertEqual(git.call_args.args[0], "diff")
            build.side_effect = subprocess.CalledProcessError(1, "build")
            with self.assertRaises(subprocess.CalledProcessError):
                refresh.main()
            self.assertEqual(git.call_args.args[0], "switch")

    def test_stops_after_repeated_conflicts(self):
        with mock.patch.object(refresh, "git", return_value=1), mock.patch.object(refresh.subprocess, "run"), \
                mock.patch.object(refresh.time, "sleep") as sleep:
            with self.assertRaises(SystemExit):
                refresh.main()
            self.assertEqual(sleep.call_count, 5)
