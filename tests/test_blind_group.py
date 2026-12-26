"""Local multi-reader sessions. 使用临时目录测试多人盲读。"""
import argparse
from contextlib import ExitStack, redirect_stderr, redirect_stdout
import io
import json
from pathlib import Path
import string
import sys
import tempfile
import unittest
from unittest.mock import patch


def setUpModule():
    global blind
    root = Path(__file__).resolve().parents[1]
    paths = [str(root / "tools"), str(root / "problems/paper-check/tools")]
    with patch.object(sys, "path", paths + sys.path):
        import blind


class BlindGroup(unittest.TestCase):
    def setUp(self):
        stack = ExitStack()
        self.addCleanup(stack.close)
        base = Path(stack.enter_context(tempfile.TemporaryDirectory())).resolve()
        stack.enter_context(patch.object(blind, "CACHE", base))
        stack.enter_context(patch.object(blind, "world", side_effect=AssertionError("read community")))
        stack.enter_context(patch.object(blind.papers, "Catalog", side_effect=AssertionError("read catalogue")))
        self.parser = argparse.ArgumentParser()
        blind.configure(self.parser)
        self.prompt = "独立复算。 Recompute independently.\n"
        prompt = base / "question.txt"
        prompt.write_bytes(self.prompt.encode())
        self.local = ("start", "--prompt-file", str(prompt))
        self.file = base / "answer.txt"

    def command(self, *args, reject=False):
        options = self.parser.parse_args([*args, "--json"])
        with redirect_stdout(io.StringIO()) as out:
            if reject:
                with self.assertRaises(ValueError):
                    blind.run(options)
                self.assertEqual(out.getvalue(), "")
                return
            blind.run(options)
        return json.loads(out.getvalue())

    def answer(self, session, reader, text, *args):
        self.file.write_bytes(text.encode())
        return self.command("answer", session, "--reader", reader, "--file", str(self.file), *args)

    def test_reader_counts_and_all_slots(self):
        slots = list(string.ascii_uppercase)
        for count in range(2, 27):
            doc = self.command(*self.local, "--readers", str(count))
            self.assertEqual(doc["readers"], slots[:count])
        session = doc["session"]
        for i, reader in enumerate(slots):
            receipt = self.answer(session, reader, "Reply " + reader)
            self.assertEqual(receipt["missing_readers"], slots[i + 1:])
            self.assertEqual(receipt["can_reveal"], reader == "Z")
        self.assertEqual(self.command("report", session)["outcomes"]["answered"], 26)

    def test_invalid_combinations(self):
        for count in ("0", "1", "27"):
            self.command(*self.local, "--readers", count, reject=True)
        with redirect_stderr(io.StringIO()), self.assertRaises(SystemExit):
            self.command(*self.local, "--pair", "--readers", "2")
        for group in (("--pair",), ("--readers", "3")):
            self.command("start", "--mode", "open", *group, reject=True)
        for extra in (("10.1234/example",), ("--seed", "x"), ("--mode", "open")):
            self.command(*self.local, *extra, reject=True)

    def test_rejected_answers_leave_slots_free(self):
        session = self.command(*self.local, "--readers", "3")["session"]
        self.file.write_bytes(b"Draft")
        for flag, value in (("--reader", "Z"), ("--minutes", "0"), ("--minutes", "-1"),
                            ("--method", "two\nlines"), ("--conclusion", "x" * 81)):
            with self.subTest(flag=flag, value=value):
                self.command("answer", session, "--file", str(self.file), flag, value, reject=True)
        self.assertEqual(self.answer(session, "A", "Reply")["missing_readers"], ["B", "C"])

    def test_pair_compatibility(self):
        for group in (("--pair",), ("--readers", "2")):
            doc = self.command(*self.local, *group)
            self.assertEqual(doc["readers"], ["A", "B"])
            session = doc["session"]
            self.answer(session, "B", "Reply")
            self.answer(session, "A", "No access", "--outcome", "unavailable")
            self.assertFalse(self.command("reveal", session)["pair"]["both_answered"])
            self.assertEqual(self.command("report", session)["outcomes"]["answered"], 1)

    def test_damaged_first_answer_does_not_commit_second(self):
        session = self.command(*self.local, "--pair")["session"]
        self.answer(session, "A", "First")
        folder = blind.CACHE / session
        (folder / "A.json").write_bytes(b"{}")
        self.command("answer", session, "--reader", "B", "--file", str(self.file), reject=True)
        self.assertFalse((folder / "B.json").exists())

    def test_local_prompt_reveal_and_report(self):
        doc = self.command(*self.local, "--readers", "5")
        session = doc["session"]
        self.assertEqual((doc["mode"], doc["prompt"]), ("custom", self.prompt))
        labels = ("--model", "private-model", "--conclusion", "相符", "--method", "复算", "--minutes", "7")
        self.answer(session, "A", "First", *labels)
        self.answer(session, "B", "Second", "--conclusion", "相符", "--method", "估算", "--minutes", "3")
        self.answer(session, "E", "Failed", "--outcome", "error", *labels)
        receipt = self.answer(session, "D", "No access", "--outcome", "unavailable", *labels)
        self.assertEqual(receipt["missing_readers"], ["C"])
        self.assertFalse(receipt["can_reveal"])
        self.assertEqual(self.command("prompt", session), doc)
        self.command("report", session, reject=True)
        self.command("reveal", session, reject=True)
        self.command("reveal", session, "--anonymous", reject=True)
        last = self.answer(session, "C", "Unclear", "--outcome", "inconclusive", *labels)
        self.assertTrue(last["can_reveal"])
        with patch.object(blind.secrets.SystemRandom, "shuffle", side_effect=list.reverse):
            anon = self.command("reveal", session, "--anonymous")
        self.assertEqual(anon, dict(prompt=self.prompt, answers=["Failed", "No access", "Unclear", "Second", "First"]))
        report = self.command("report", session)
        for private in (session, "private-model", "First", "相符", "复算"):
            self.assertNotIn(private, json.dumps(report, ensure_ascii=False))
        self.assertEqual(report["total"], 5)
        self.assertEqual(report["outcomes"], dict(answered=2, inconclusive=1, unavailable=1, error=1))
        self.assertEqual(report["conclusions"]["groups"], [["A", "B"]])
        self.assertFalse(report["conclusions"]["majority"])
        self.assertFalse(report["conclusions"]["unanimous"])
        self.assertEqual(report["methods"]["groups"], [["A"], ["B"]])
        self.assertEqual(report["mode"], "custom")
        self.assertEqual(report["minutes"], dict(reported=5, missing=0, total=31))
        full = self.command("reveal", session)
        self.assertNotIn("paper", full)
        first = full["answers"][0]
        self.assertEqual((first["method"], first["minutes"], first["conclusion"]), ("复算", 7, "相符"))
