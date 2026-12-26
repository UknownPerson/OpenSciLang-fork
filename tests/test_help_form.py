"""普通求助与正式投稿的边界。"""
import re, sys, unittest
from pathlib import Path

GITHUB = Path(__file__).resolve().parents[1] / ".github"
sys.path.insert(0, str(GITHUB / "scripts"))
import webform  # noqa: E402
import lib  # noqa: E402


def template(name):
    return (GITHUB / "ISSUE_TEMPLATE" / f"{name}.yml").read_text(encoding="utf-8")


class HelpForm(unittest.TestCase):
    def test_help_templates(self):
        en, zh = template("help"), template("zh-help")
        for form in (en, zh):
            self.assertIn('title: "[Help] "', form)
            self.assertNotRegex(form, r"(?m)^      label: (Record ID|相关记录编号)$")
        fields = re.compile(r"^  - type: .+|^    id: .+|^      required: .+", re.M)
        self.assertEqual(fields.findall(en), fields.findall(zh))

    def test_form_boundary(self):
        self.addCleanup(lib.use, lib.tr("zh", "en"))
        for prefix in ("", "zh-"):
            help_label = re.search(r"^      label: (.+)$", template(prefix + "help"), re.M)[1]
            for name in ("question", "contribute"):
                with self.subTest(template=prefix + name):
                    labels = re.findall(r"^      label: (.+)$", template(prefix + name), re.M)
                    body = "\n\n".join(f"### {label}\n\n{label}" for label in labels)
                    form = webform.read_form(body.replace("\n", "\r\n"))
                    self.assertEqual(form["target"], labels[0])
                    self.assertIn("title", form)
                    self.assertEqual("how" in form, name == "contribute")
                    self.assertEqual(webform.read_form(body, "[Help] Example"), {})
                    self.assertEqual(webform.read_form(body, " [help] 示例"), {})
                    for intro in (f"### {help_label}", "Example", "### " + labels[0] + " example"):
                        self.assertEqual(webform.read_form(f"{intro}\n\n{body}"), {})

    def test_workflow_filter(self):
        workflow = (GITHUB / "workflows/webform.yml").read_text(encoding="utf-8")
        self.assertIn("!startsWith(github.event.issue.title, '[Help]')", workflow)
        for label in ("Record ID", "相关记录编号"):
            self.assertIn(f"startsWith(github.event.issue.body, '### {label}')", workflow)
        self.assertNotIn("contains(github.event.issue.body", workflow)


if __name__ == "__main__":
    unittest.main()
