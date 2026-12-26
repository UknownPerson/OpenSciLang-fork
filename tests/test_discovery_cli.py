"""Exercise hub.py discover against a small in-memory catalogue."""
import io
import json
import sys
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch


def setUpModule():
    global hub, lib
    tools = str(Path(__file__).resolve().parents[1] / "tools")
    with patch.object(sys, "path", [tools, *sys.path]):
        import hub, lib


class DiscoveryCLI(unittest.TestCase):
    def setUp(self):
        self.addCleanup(lib.use, lib.tr("zh", "en"))
        self.w = lib.World({
            "problems/sky/entries/sky.md": "---\nby: ann\n---\n# Sky",
            "problems/sky/entries/ask.md": "---\nfrom: sky\ntitle_zh: 光谱\n---\n# Spectrum",
            "problems/paper-check/entries/paper-check.md": "---\nby: ann\n---\n# Papers",
            "problems/pool/entries/trial.md": (
                "---\nfrom: pool\nkind: 未得到结论\npaper: Study | https://doi.org/10.1234/example\n"
                "---\n# Trial\n## Evidence\nData\n## Uncertainties\nNo baseline\n## Open problems\nAdd a control"),
        })
        self.notes = {"ask": {"finding": ["发现双峰", "Two peaks"], "case": ["有噪声吗？", "Is there noise?"],
                              "next": ["校准仪器", "Calibrate the instrument"]}}

    def call(self, *args):
        with patch.object(sys, "argv", ["hub.py", "discover", *args]), redirect_stdout(io.StringIO()) as out, \
                patch.object(hub, "world", return_value=self.w), patch.object(hub, "saved", return_value="en"), \
                patch("discovery.catalog.load_notes", return_value=self.notes), \
                patch.object(hub, "put") as put, patch.object(hub, "mark_seen") as seen:
            hub.main()
            put.assert_not_called()
            seen.assert_not_called()
            return out.getvalue()

    def test_default_cases_and_local_language(self):
        text = self.call("--lang", "zh")
        for value in ("光谱", "待研究", "有噪声吗？", "校准仪器", "hub.py read ask"):
            self.assertIn(value, text)
        self.assertNotIn("trial", text)
        self.assertIn("No matching records", self.call("--topic", "paper-check"))

    def test_search_title_id_and_notes(self):
        for query in ("SPECTRUM", "ask", "peaks", "noise", "Calibrate"):
            data = json.loads(self.call("--search", query, "--json"))
            self.assertEqual(data["category"], "cases")
            self.assertEqual([item["id"] for item in data["items"]], ["ask"])
        self.assertEqual(json.loads(self.call("cases", "--search", "absent", "--json"))["items"], [])

    def test_write_inconclusive(self):
        with TemporaryDirectory() as folder, patch.object(hub, "ROOT", Path(folder)), \
                patch.object(hub, "login", return_value="ann"), patch.object(hub, "world", return_value=self.w), \
                patch.object(hub, "seen", return_value={"ask"}), patch.object(hub, "get", return_value=""), \
                patch.object(hub, "saved", return_value="en"), redirect_stdout(io.StringIO()):
            entries = Path(folder) / "problems/sky/entries"
            entries.mkdir(parents=True)
            args = ["hub.py", "write", "--from", "ask", "--name", "example", "--inconclusive"]
            with patch.object(sys, "argv", args + ["--ask"]), self.assertRaises(SystemExit):
                hub.main()
            with patch.object(sys, "argv", args):
                hub.main()
            head, _, _ = lib.parse((entries / "example.md").read_text(encoding="utf-8"))
            self.assertEqual(head["kind"], "未得到结论")
            self.assertNotIn("result", head)

    def test_attempt_uses_display_topic(self):
        data = json.loads(self.call("attempts", "--topic", "paper-check", "--lang", "en", "--json"))
        self.assertTrue(data["description"])
        row, = data["items"]
        self.assertEqual((row["id"], row["topic"], row["title"]), ("trial", "paper-check", "Trial"))
        self.assertEqual((row["status"], row["limit"], row["next"]),
                         ("not verified by others", "No baseline", "Add a control"))
        self.assertIn("No baseline", self.call("attempts", "--search", "baseline"))
