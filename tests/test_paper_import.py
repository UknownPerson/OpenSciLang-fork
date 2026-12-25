"""Local bibliography parsing, independent of the catalogue and the CLI."""
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "problems/paper-check/tools"))
try:
    from bibliography import bibtex, ris
finally:
    sys.path.pop(0)


class BibTeX(unittest.TestCase):
    def test_literals_and_order(self):
        text = """@article{a, title={中文}, DOI =
            { https://doi.org/10.1000/X%28Y%29 }, year=2026}
            @misc(b, doi="doi: 10.1000/MiX(2)",)@book{c,doi={10.1000/A}}
            @book{d,doi={10.1000/A}}"""
        self.assertEqual(bibtex("\ufeff" + text), [
            "https://doi.org/10.1000/X%28Y%29", "doi: 10.1000/MiX(2)", "10.1000/A", "10.1000/A"])

    def test_private_fields_are_opaque(self):
        text = r'''@article{a, note={私人笔记, doi={10.1000/private},
            @article{hidden, doi="10.1000/hidden"}
            {more "text"}}, url={https://doi.org/10.1000/url}}
            @misc(b, title="text {protected "quotes"}",
                note="escaped \", doi={10.1000/private}, @book(c,doi={10.1000/nested})",
                doi="10.1000/Public")
            @book{d, note={\}, doi="10.1000/private"}, otherdoi={10.1000/other}}'''
        self.assertEqual(bibtex(text), ["", "10.1000/Public", ""])

    def test_comments_and_directives(self):
        text = """% @article{a, doi={10.1000/comment}}
            @COMMENT{ignored, doi="10.1000/x",
            @article{b, doi={10.1000/inner}}}
            @comment(ignored (nested) @book(c, doi="10.1000/inner"))
            @String{foo = "text, doi={10.1000/macro}"}@preamble{"doi={10.1000/preamble}"}
            @book{d, % }, doi="10.1000/comment"
                title={Title}, % doi={10.1000/comment},
                doi = "10.1000/Real" % , doi={10.1000/comment}
            } % @misc{e, doi={10.1000/comment}}
            doi={10.1000/outside}"""
        self.assertEqual(bibtex(text.replace("\n", "\r\n")), ["10.1000/Real"])

    def test_comment_cannot_close_private_note(self):
        text = """@misc{a, note={text
            % }, doi={10.1000/private}
            }}
            @misc{b, note={% }, doi={10.1000/private}
            }}
            @book{c, note="text
            % ", doi={10.1000/private}
            ", doi={https://doi.org/10.1000/ABC?lang=en#page}}"""
        self.assertEqual(bibtex(text), ["", "", "https://doi.org/10.1000/ABC?lang=en#page"])

    def test_missing_conflicting_and_unsupported(self):
        text = """@misc{a}@misc{b, doi={10.1000/a}, DOI="10.1000/b"}
            @misc{c, doi={10.1000/a}, DOI=" 10.1000/a "}
            @misc{d, doi={10.1000/a}, doi=macro}
            @misc{e, doi="10.1000/a" # "suffix"}
            @misc{f, doi={private 10.1000/a}}
            @misc{g, doi={10.1000/a 10.1000/b}}
            @misc{h, doi={10.1000/a;10.1000/b}}"""
        self.assertEqual(bibtex(text), ["", "", "10.1000/a", "", "", "", "", ""])

    def test_deep_nesting_and_truncation(self):
        nested = "{" * 20000 + ",doi={10.1000/private}" + "}" * 20000
        self.assertEqual(bibtex("@book{k,note=" + nested + ",doi={10.1000/X}}"), ["10.1000/X"])
        for opening in ('"', "{"):
            text = "@misc{k,doi={10.1000/X},note=" + opening + "\n@book{k,doi={10.1000/private}}" * 5000
            self.assertEqual(bibtex(text), [""])


class RIS(unittest.TestCase):
    def test_only_complete_records_and_column_one_tags(self):
        text = """DO  - 10.1000/outside
ER  -
TY  - JOUR
N1  - 私人笔记 DO  - 10.1000/note
      DO  - 10.1000/continuation
UR  - https://doi.org/10.1000/url
ER  -
TY  - JOUR
DO  - 10.1000/interrupted
TY  - BOOK
do\t-  HTTP://dx.doi.org/10.1000/MiXeD%2FX
ER  -
DO  - 10.1000/outside
TY  - JOUR
DO  - 10.1000/truncated"""
        self.assertEqual(ris("\ufeff" + text.replace("\n", "\r\n")),
                         ["", "HTTP://dx.doi.org/10.1000/MiXeD%2FX"])

    def test_duplicates_and_non_identifiers(self):
        text = ("TY  - JOUR\nDO  - 10.1000/A\nDO  - 10.1000/A\nER  -\n"
                "TY  - JOUR\nDO  - 10.1000/B\nDO  - 10.1000/C\nER  -\n"
                "TY  - JOUR\nDO  - see 10.1000/D\nER  -\n"
                "TY  - JOUR\nDO  - arXiv:2301.00001\nER  -")
        self.assertEqual(ris(text), ["10.1000/A", "", "", ""])

    def test_many_unterminated_records(self):
        self.assertEqual(ris("TY  - JOUR\nDO  - 10.1000/incomplete\n" * 20000), [])


if __name__ == "__main__":
    unittest.main()
