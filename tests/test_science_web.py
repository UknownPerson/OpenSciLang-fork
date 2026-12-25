"""用内存中的网页表单和上传文件检查方法引用，不访问网络或提交记录。"""
import json, sys, unittest
from pathlib import Path
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / ".github/scripts"))
import webform  # noqa: E402
import check, lib, methods  # noqa: E402


RECORDS = {
    "problems/sample/entries/sample.md": "---\nfrom:\n---\n# Topic\n",
    "problems/sample/entries/first.md": "---\nfrom: sample\n---\n# First\n## Evidence\nExample\n",
    "problems/other/entries/scale-2.md": "---\nfrom: other\n---\n# Scale\n## Evidence\nExample\n",
}
METHOD = dict(name="Scale", description="Double an integer",
              variables={"x": dict(type="integer", unit="1", description="Input")},
              domain="x >= 0", expression="2 * x", output=dict(type="integer", unit="1"))


def claim(**fields):
    return json.dumps(dict(version=1, statement="Doubling zero gives zero.",
                           source=dict(url="https://example.org", locator="Table 1", version="1"),
                           assumptions=["Integer inputs"], falsifier="A nonzero result",
                           limitations=["Synthetic example"], **fields)).encode()


class ScienceWeb(unittest.TestCase):
    def upload(self, data, name="claim.json", how="Result of follow-up research"):
        url = "https://github.com/user-attachments/files/123/renamed.json"
        csv = "https://github.com/user-attachments/files/124/data.csv"
        store = {url: (data, "application/json"), csv: (b"x\n0\n", "text/csv")}
        form = dict(target="first", how=how, title="Double zero", proof="Input zero",
                    did=f"uses: [body]\n[{name}]({url})\n{csv}")
        issue = dict(number=12, created_at="2025-01-01T00:00:00Z", user=dict(login="Eve"))
        path, text, errors = webform.to_entry(form, issue, lib.World(RECORDS))
        self.assertEqual(errors, [])
        text, files, errors = webform.take_files(path, text, {}, store.__getitem__)
        self.assertEqual(errors, [])
        entry = lib.Entry(path, text)
        folder = f"problems/sample/files/{entry.id}"
        self.assertEqual(files, {f"{folder}/{name}": data, f"{folder}/data.csv": b"x\n0\n"})
        self.assertEqual(entry.parts["研究过程"], f"uses: [body]\n[{name}](../files/{entry.id}/{name})\n"
                                               f"[data.csv](../files/{entry.id}/data.csv)")
        with patch.object(check, "read_files", return_value=RECORDS), \
             patch.object(methods, "document", return_value=({"method": METHOD}, "stored/claim.json")):
            errors, human, _ = webform.check_form(RECORDS, path, text, files, issue["user"]["login"])
        return entry, errors, human

    def test_follow_up(self):
        for ref, uses in (("scale-2", ["first", "scale-2"]), ("first", ["first"])):
            with self.subTest(ref=ref):
                entry, errors, human = self.upload(claim(method=dict(ref=ref)))
                self.assertEqual((entry.get("from"), entry.list("uses")), ("first", uses))
                self.assertEqual((errors, human), ([], []))

    def test_existing_citations_keep_order(self):
        head = "---\nfrom: sample\nuses: [first, second, first]\nissue: 12\n---\n"
        result = webform.cite_method(head, claim(method=dict(ref="scale-2")))
        self.assertEqual(result, "---\nfrom: sample\nuses: [first, second, scale-2]\nissue: 12\n---\n")

    def test_verification(self):
        entry, errors, human = self.upload(claim(method=dict(ref="first")), how="Verification: results agree")
        self.assertEqual((entry.get("from"), entry.get("about"), entry.list("uses")),
                         ("sample", "first", ["first"]))
        self.assertEqual(errors, [])
        self.assertTrue(human)

    def test_other_uploads(self):
        for name, data in (("data.json", claim(method=dict(ref="scale-2"))),
                           ("claim.json", claim()), ("claim.json", claim(method=METHOD))):
            with self.subTest(name=name, data=data):
                entry, errors, human = self.upload(data, name)
                self.assertEqual((entry.get("from"), entry.list("uses")), ("first", ["first"]))
                self.assertEqual((errors, human), ([], []))

    def test_invalid_claim_left_for_checker(self):
        for data in (b"{", b"\xff", claim(method=dict(ref="bad]\nby: other")),
                     claim(method=dict(ref=42)), claim(method=dict(ref="scale-2"), cases=[])):
            with self.subTest(data=data):
                entry, errors, _ = self.upload(data)
                self.assertEqual(entry.list("uses"), ["first"])
                self.assertIn("claim.json", " ".join(errors))

    def test_method_checked_after_citation(self):
        for method, field in ((dict(ref="missing"), "missing"),
                              (dict(ref="scale-2", sha256="0" * 64), "method.sha256")):
            with self.subTest(method=method):
                entry, errors, _ = self.upload(claim(method=method))
                self.assertEqual(entry.list("uses"), ["first", method["ref"]])
                self.assertIn(field, " ".join(errors))

    def test_input_signature(self):
        case = dict(name="zero", kind="example", inputs={"wrong": 0}, expected=0)
        entry, errors, _ = self.upload(claim(method=dict(ref="scale-2"), cases=[case]))
        self.assertEqual(entry.list("uses"), ["first", "scale-2"])
        self.assertIn("cases[0].inputs", " ".join(errors))


if __name__ == "__main__":
    unittest.main()
