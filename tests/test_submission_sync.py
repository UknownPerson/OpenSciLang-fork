"""用本地 Git 仓库模拟研究期间主分支更新工作流。"""
import io
import subprocess
import sys
import tempfile
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from types import SimpleNamespace
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
import hub  # noqa: E402

BRANCH = "explore-1226-021801"
WORKFLOW = ".github/workflows/handin.yml"
RECORD = "problems/paper-check/entries/example.md"
DATA = "problems/paper-check/files/example/quotes.csv"


def git(root, *args):
    return subprocess.run(["git", "-c", "commit.gpgsign=false", *args], cwd=root,
                          capture_output=True, check=True, encoding="utf-8").stdout.strip()


def write(root, name, data):
    path = root / name
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(data)


class SubmissionSync(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        root = Path(temp.name)
        self.up, self.local, self.fork = root / "main", root / "local", root / "fork"
        git(root, "init", "-q", "-b", "main", "main")
        git(root, "init", "-q", "--bare", "fork")
        write(self.up, WORKFLOW, b"first\n")
        self.commit()
        git(root, "clone", "-q", "-o", "upstream", "main", "local")
        git(self.local, "remote", "add", "fork", str(self.fork))
        git(self.local, "switch", "-qc", BRANCH)
        for key, value in (("user.name", "ann"), ("user.email", "ann@users.noreply.github.com"),
                           ("commit.gpgsign", "false"), ("hub.login", "ann"), ("hub.fork", "ann/fork"),
                           (f"branch.{BRANCH}.hubpr", "109")):
            git(self.local, "config", "--local", key, value)
        write(self.local, RECORD, b"original submission\n")
        write(self.local, DATA, b"abc,def\n")

    def commit(self):
        git(self.up, "add", "-A")
        git(self.up, "-c", "user.name=main", "-c", "user.email=main@example.org", "commit", "-qm", "main")

    def submit(self):
        result = dict(errors=[], human=[], warns=[], added=[{"id": "example"}])
        with mock.patch.object(hub, "ROOT", self.local), mock.patch.object(hub, "world"), \
                mock.patch.object(hub, "api", side_effect=AssertionError("unexpected GitHub call")), \
                mock.patch.object(hub.checker, "run", return_value=result), redirect_stdout(io.StringIO()):
            hub.cmd_submit(SimpleNamespace(title="New record"))

    def test_sync_keeps_the_same_record_and_attachment(self):
        write(self.up, WORKFLOW, b"new workflow\n")
        write(self.up, "README.md", b"other changes\n")
        self.commit()
        self.submit()
        self.assertEqual(git(self.fork, "rev-parse", BRANCH + "^"), git(self.up, "rev-parse", "HEAD"))
        self.assertEqual(git(self.fork, "show", f"{BRANCH}:{WORKFLOW}"), "new workflow")
        self.assertEqual(git(self.fork, "show", f"{BRANCH}:{RECORD}"), "original submission")
        self.assertEqual(git(self.fork, "show", f"{BRANCH}:{DATA}"), "abc,def")
        self.assertEqual(git(self.fork, "diff", "--name-only", BRANCH + "^", BRANCH).splitlines(), [RECORD, DATA])
        self.assertEqual(git(self.local, "status", "--porcelain"), "")

    def test_no_rebase_for_unrelated_changes(self):
        before = git(self.local, "rev-parse", "HEAD")
        write(self.up, "README.md", b"update\n")
        self.commit()
        self.submit()
        self.assertEqual(git(self.fork, "rev-parse", BRANCH + "^"), before)

    def test_same_path_never_pushed(self):
        write(self.up, WORKFLOW, b"new workflow\n")
        write(self.up, RECORD, b"other submission\n")
        self.commit()
        with self.assertRaises(SystemExit):
            self.submit()
        self.assertEqual(git(self.fork, "branch", "--list"), "")
        self.assertEqual(git(self.local, "show", "HEAD:" + RECORD), "original submission")

    def test_initial_submission_never_absorbs_an_existing_git_operation(self):
        write(self.local, ".git/MERGE_HEAD", b"in progress\n")
        before = git(self.local, "rev-parse", "HEAD")
        with self.assertRaises(SystemExit):
            self.submit()
        self.assertEqual(git(self.local, "rev-parse", "HEAD"), before)
        self.assertEqual(git(self.fork, "branch", "--list"), "")

    def test_local_changes_after_commit_prevent_sync(self):
        write(self.up, WORKFLOW, b"new workflow\n")
        self.commit()
        git(self.local, "add", "-A")
        git(self.local, "commit", "-qm", "record")
        before = git(self.local, "rev-parse", "HEAD")
        write(self.local, DATA, b"new local edits\n")
        with mock.patch.object(hub, "ROOT", self.local), self.assertRaises(SystemExit):
            hub.sync_record_base()
        self.assertEqual(git(self.local, "rev-parse", "HEAD"), before)
        self.assertEqual((self.local / DATA).read_bytes(), b"new local edits\n")
