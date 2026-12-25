"""Exercise the same command a reader can use offline."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from tools import science


class ScienceCLI(unittest.TestCase):
    def call(self, *args, ok=True):
        hub = Path(__file__).resolve().parents[1] / "tools/hub.py"
        result = subprocess.run([sys.executable, str(hub), "science", *args],
                                capture_output=True, encoding="utf-8")
        self.assertEqual(result.returncode, 0 if ok else 1, result.stderr)
        self.assertNotIn("Traceback", result.stderr)
        return result.stdout

    def test_examples_are_reproducible_from_json(self):
        menu = self.call()
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "example.json"
            for name in science.NAMES:
                with self.subTest(name=name):
                    self.assertIn(name, menu)
                    demo = json.loads(self.call(name, "--example"))
                    self.assertEqual(name, demo["method"])
                    self.assertTrue(demo["result"])
                    path.write_text(json.dumps(demo["input"]), encoding="utf-8-sig")
                    self.assertEqual(science.calculate(name, path), demo)

    def test_reject_ambiguous_or_unsafe_input(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "bad.json"
            for bad in ('{"x": 1, "x": 2}', '[1]', '{"x": NaN}', '{"value": 1.2}',
                        " " * 65536 + "{}", "[" * 4000 + "]" * 4000):
                path.write_bytes(bad.encode())
                with self.assertRaises(ValueError):
                    science.read_input(path)
            self.call("units", "--input", str(path), ok=False)
        self.call("units", ok=False)
        self.call("--example", ok=False)
        with self.assertRaises(ValueError):
            science.calculate("../other")
