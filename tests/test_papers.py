"""Paper checks: all tests use the pinned catalogue or synthetic local inputs."""
import argparse
import contextlib
import io
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "tools"), str(ROOT / "problems/paper-check/tools")]
import blind, papers, paper_pages, lib  # noqa: E402


TASK = "elastic-082678c8d759"
DOI = "10.3390/ma15031002"


def fixture():
    text = ("---\nby: reader\nat: 20250101-000000\nfrom: paper-check\n"
            "---\n# SPOILER-1308.608\n## Evidence\n[Original](https://doi.org/" + DOI + ")\n")
    return lib.World({"problems/paper-check/entries/answer.md": text,
                      "problems/paper-check/entries/removed.md": text.replace("by:", "hidden: 隐私\nby:")})


def arguments(module, *argv):
    parser = argparse.ArgumentParser()
    module.configure(parser)
    return parser.parse_args(argv)


class Catalogue(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.cat = papers.Catalog(fixture())

    def select(self, *args):
        return self.cat.select(arguments(papers, *args))[0]

    def test_snapshot(self):
        c = self.cat
        self.assertEqual(len(c.by_key), 10000)
        self.assertEqual(len(c.tasks), len(c.by_key))
        self.assertEqual(set(c.tracks), set(papers.TRACKS))
        self.assertEqual(len(c.tracks), 50)
        self.assertEqual(set(papers.FIELDS), {t["field"] for t in c.tracks.values()})
        self.assertEqual(len(c.flags), 13)
        self.assertTrue(c.flags.keys() <= c.tasks.keys())
        self.assertTrue(all(t.get("compare", t["source"]) in c.sources for t in c.tasks.values()))
        self.assertEqual(self.cat.lookup(TASK), DOI)
        self.assertEqual(json.loads((papers.DATA / "atlas.provenance.json").read_bytes())["sha256"], papers.SNAPSHOT)

    def test_filters(self):
        self.assertIn(DOI, self.select("flatwise", "--field", "材料科学", "--year", "2021-2022",
                                      "--role", "modeler", "--track", "elastic"))
        self.assertNotIn(DOI, self.select("--year", "2021"))
        self.assertEqual(self.select("--track", "弹性模量"), self.select("--track", "Elastic modulus"))
        self.assertEqual(self.select("--status", "studied"), [DOI])
        self.assertEqual(self.select("--status", "unverified"), [DOI])
        self.assertNotIn(DOI, self.select("--status", "new"))
        for year in ("22", "2025-2024"):
            with self.assertRaises(ValueError):
                self.select("--year", year)

    def test_sample(self):
        keys = self.select("--random", "8")
        self.assertEqual(len(keys), 9987)
        self.assertFalse(any(self.cat.by_key[k]["id"] in self.cat.flags for k in keys))
        self.assertEqual(len(self.select("--random", "2", "--include-flagged")), 10000)
        one, seed = papers.draw(keys, 10, "same")
        self.assertEqual(len(set(one)), 10)
        self.assertEqual(one, papers.draw(list(reversed(keys)), 10, seed)[0])
        for n in (0, -1, len(keys) + 1):
            with self.assertRaises(ValueError):
                papers.draw(keys, n, seed)

    def test_references_and_hidden(self):
        self.assertEqual([x["id"] for x in self.cat.details(DOI)["related"]], ["answer"])
        self.assertEqual(papers.identifier("https://arxiv.org/pdf/2301.00001v2#page=8"), "arxiv:2301.00001v2")
        self.assertEqual(papers.identifier("https://pmc.ncbi.nlm.nih.gov/articles/PMC12291106/"), "PMC12291106")
        self.assertEqual(papers.identifier("https://doi.org/10.1007/JHEP06%282020%29067"), "10.1007/jhep06(2020)067")
        self.assertEqual(papers.identifier("https://arxiv.org/pdf/2301.00001v2.pdf"), "arxiv:2301.00001v2")
        for x in ("", "https://example.org/10.1000/test", "10.1000/a\nother", "../a"):
            with self.assertRaises(ValueError):
                papers.identifier(x)

    def test_topic_rollup_counts_unique_records_and_preserves_parents(self):
        import build
        files = {"problems/paper-check/entries/paper-check.md": "---\nby: bob\n---\n# Paper checks"}
        for name, link in (("one", "https://doi.org/" + DOI), ("two", "https://doi.org/" + DOI),
                           ("astro", "https://arxiv.org/pdf/2301.00001v2#page=8"),
                           ("sample", "https://pmc.ncbi.nlm.nih.gov/articles/PMC12291106/"),
                           ("book", "https://en.wikisource.org/wiki/Example"),
                           ("guess", "https://conjectures.claude.com/1"), ("hidden", "https://doi.org/" + DOI)):
            text = f"---\nby: ann\nfrom: pool-classic\npaper: A title | {link}\n---\n# {name}\n## Evidence\nSample"
            files[f"problems/pool/entries/{name}.md"] = text.replace("by:", "hidden: 隐私\nby:") if name == "hidden" else text
        files["problems/paper-check/entries/direct.md"] = "---\nfrom: paper-check\n---\n# Direct\n## Evidence\nSample"
        w = lib.World(files)
        self.assertEqual(set(w.topic_records("paper-check")), {"paper-check", "one", "two", "astro", "sample", "direct"})
        self.assertEqual(w.under("paper-check"), ["paper-check", "direct"])
        self.assertEqual(w.entries["one"].get("from"), "pool-classic")
        docs = dict(paper_pages.pages(w, ""))
        before = lib.tr("zh", "en")
        self.addCleanup(lib.use, before)
        for lang, suffix, here in (("en", ".md", "README.md"), ("zh", ".zh.md", "zh/README.md")):
            lib.use(lang)
            index = "problems/paper-check/pages/catalog/records" + suffix
            page = docs[index]
            self.assertEqual(page.count("/pages/one" + suffix), 1)
            self.assertIn("/pages/two" + suffix, page)
            self.assertNotIn("/pages/hidden", page)
            home = "\n".join(build.paper_links(w, here))
            self.assertIn("**5", home)
            self.assertIn("(" + ("../" if lang == "zh" else "") + index + ")", home)
            self.assertIn("(" + ("../" if lang == "zh" else "") + "docs/replay" + suffix + ")", home)
            topic = "\n".join(build.paper_links(w, "problems/paper-check/README" + suffix))
            self.assertIn("(../../docs/replay" + suffix + ")", topic)

    def test_import(self):
        with tempfile.TemporaryDirectory() as tmp:
            f = Path(tmp) / "papers.txt"
            f.write_text(f"doi:{DOI}\nhttps://doi.org/{DOI}\ninvalid\narXiv:2301.00001v2\n", encoding="utf-8-sig")
            self.assertEqual(papers.import_list(f), ([DOI, "arxiv:2301.00001v2"], dict(invalid=1, duplicates=1)))
            self.assertEqual(self.select("--list", str(f), "--year", "2022"), [DOI])
            f = f.with_suffix(".ris")
            f.write_text(f"TY  - JOUR\nN1  - private\nDO  - {DOI}\nER  - \nTY  - JOUR\nDO  - 10.1000/skip", encoding="utf-8")
            self.assertEqual(papers.import_list(f)[0], [DOI])
            f = f.with_suffix(".bib")
            f.write_text('@article{example, doi={' + DOI + '}, note={PRIVATE}}', encoding="utf-8")
            self.assertEqual(papers.import_list(f)[0], [DOI])
            f.write_bytes(b"a" * 2_097_153)
            with self.assertRaises(ValueError):
                papers.import_list(f)

    def test_pages(self):
        out = dict(paper_pages.pages(fixture(), ""))
        self.assertEqual(len(out), 102)
        for ext in (".zh.md", ".md"):
            page = out["problems/paper-check/pages/catalog/elastic" + ext]
            self.assertIn(TASK, page)
            self.assertIn("../../../paper-check/pages/answer" + ext, page)
            self.assertNotIn("SPOILER", page)
            self.assertNotIn("removed", page)
            self.assertEqual(sum(out[f"problems/paper-check/pages/catalog/{tid}{ext}"].count("](https://doi.org/")
                                 for tid in self.cat.tracks), 10000)


class BlindReading(unittest.TestCase):
    def setUp(self):
        self.addCleanup(lib.use, lib.tr("zh", "en"))
        d = tempfile.TemporaryDirectory()
        self.addCleanup(d.cleanup)
        self.base = Path(d.name).resolve()
        for name, value in (("CACHE", self.base), ("world", fixture)):
            p = patch.object(blind, name, value)
            p.start()
            self.addCleanup(p.stop)
        self.file = self.base / "answer.txt"
        self.file.write_text("RAW first answer.\n", encoding="utf-8")

    def output(self, *args):
        with contextlib.redirect_stdout(io.StringIO()) as out:
            blind.run(arguments(blind, *args))
        return out.getvalue()

    def command(self, *args):
        return json.loads(self.output(*args, "--json"))

    def test_free_and_pair(self):
        doc = self.command("start", TASK, "--pair")
        session = doc["session"]
        self.assertEqual((self.base / session / "prompt.txt").read_bytes(), doc["prompt"].encode())
        self.assertIn(DOI, doc["prompt"])
        for secret in ("SPOILER", TASK, "1308.608", "1228.79", "Rattle", "modeler", "UknownPerson"):
            self.assertNotIn(secret, json.dumps(doc))
        with self.assertRaises(ValueError):
            self.command("reveal", session)
        args = ("answer", session, "--file", str(self.file))
        receipt = self.command(*args, "--model", "demo")
        self.assertEqual(receipt["missing_readers"], ["B"])
        self.assertFalse(receipt["can_reveal"])
        self.assertNotIn("text", receipt)
        with self.assertRaises(ValueError):
            self.command(*args)
        self.assertNotIn("RAW", json.dumps(self.command("prompt", session)))
        with self.assertRaises(ValueError):
            self.command("reveal", session)
        receipt = self.command(*args, "--reader", "B", "--outcome", "unavailable")
        self.assertEqual(receipt["missing_readers"], [])
        self.assertTrue(receipt["can_reveal"])
        result = self.command("reveal", session)
        self.assertFalse(result["pair"]["both_answered"])
        self.assertTrue(result["pair"]["identical_text"])
        for lang, phrase in (("zh", "不能算作验证通过"), ("en", "cannot count as verification")):
            lib.use(lang)
            message = self.command("reveal", session)["pair"]["message"]
            self.assertIn(phrase, message)
            self.assertIn(message, self.output("reveal", session))
        self.assertEqual(result["answers"][0]["text"].encode(), self.file.read_bytes())
        self.assertEqual(result["answers"][1]["outcome"], "unavailable")
        self.assertEqual(result["paper"]["related"][0]["title"], "SPOILER-1308.608")
        self.assertEqual(result["answers"][0]["prompt_sha256"], result["answers"][1]["prompt_sha256"])

    def test_pair_reverse_order_and_same_model(self):
        self.addCleanup(lib.use, lib.tr("zh", "en"))
        lib.use("zh")
        session = self.command("start", DOI, "--pair")["session"]
        args = ("answer", session, "--file", str(self.file), "--model", "same-model")
        first = self.output(*args, "--reader", "B")
        self.assertIn("还缺 A", first)
        self.assertNotIn("blind reveal", first)
        self.file.write_bytes(b"  RAW   first answer.\r\n")
        last = self.output(*args, "--reader", "A")
        self.assertIn(f"blind reveal {session} --anonymous", last)
        result = self.command("reveal", session)
        self.assertTrue(result["pair"]["both_answered"])
        self.assertTrue(result["pair"]["identical_text"])
        self.assertIn("核实作答独立性", result["pair"]["message"])
        self.assertIn(result["pair"]["message"], self.output("reveal", session))
        self.assertEqual(result["answers"][0]["text"].encode(), self.file.read_bytes())

    def test_anonymous_comparison(self):
        doc = self.command("start", TASK, "--mode", "directed", "--question", "Check Table 1.", "--pair")
        session = doc["session"]
        args = ("answer", session, "--file", str(self.file))
        first, second = "Same conclusion by method one.\n", "Same conclusion by method two.\n"
        self.file.write_bytes(first.encode())
        self.command(*args, "--reader", "A", "--model", "private-model-1")
        with self.assertRaises(ValueError):
            self.command("reveal", session, "--anonymous")
        self.file.write_bytes(second.encode())
        self.command(*args, "--reader", "B", "--model", "private-model-2")
        folder = self.base / session
        original = {p.name: p.read_bytes() for p in folder.iterdir()}
        with patch.object(blind, "world", side_effect=AssertionError("read community records")), \
                patch.object(papers, "Catalog", side_effect=AssertionError("read catalogue")), \
                patch.object(blind.secrets.SystemRandom, "shuffle", side_effect=list.reverse):
            anon = self.command("reveal", session, "--anonymous")
            self.assertEqual(anon, {"prompt": doc["prompt"], "answers": [second, first]})
            for lang, label in (("zh", "答卷"), ("en", "Reply")):
                lib.use(lang)
                text = self.output("reveal", session, "--anonymous")
                self.assertEqual(text, f"{doc['prompt']}\n{label} 1\n{second}\n\n{label} 2\n{first}\n")
        self.assertEqual(original, {p.name: p.read_bytes() for p in folder.iterdir()})
        full = self.command("reveal", session)
        self.assertEqual([row["text"] for row in full["answers"]], [first, second])
        self.assertTrue(full["pair"]["both_answered"])
        self.assertFalse(full["pair"]["identical_text"])
        self.assertIn("SPOILER", json.dumps(full["paper"]))
        (folder / "B.json").write_bytes(original["A.json"])
        with self.assertRaises(ValueError):
            self.command("reveal", session, "--anonymous")

    def test_pair_with_failure_or_insufficient_evidence(self):
        for outcome in ("error", "inconclusive"):
            with self.subTest(outcome=outcome):
                session = self.command("start", DOI, "--pair")["session"]
                args = ("answer", session, "--file", str(self.file))
                self.file.write_bytes(b"Could not finish")
                receipt = self.command(*args, "--reader", "B", "--outcome", outcome)
                self.assertEqual(receipt["missing_readers"], ["A"])
                self.assertFalse(receipt["can_reveal"])
                self.file.write_bytes(b"First answer")
                self.assertTrue(self.command(*args)["can_reveal"])
                pair = self.command("reveal", session)["pair"]
                self.assertFalse(pair["both_answered"])
                self.assertFalse(pair["identical_text"])
                self.assertNotIn("independence", pair["message"])

    def test_pair_and_open_are_incompatible(self):
        with patch.object(blind, "world", side_effect=AssertionError("read community records")):
            with self.assertRaisesRegex(ValueError, "--pair.*--mode open"):
                self.command("start", TASK, "--mode", "open", "--pair")
        self.assertFalse(any(p.is_dir() for p in self.base.iterdir()))
        for mode in ("free", "open"):
            with self.subTest(mode=mode):
                session = self.command("start", TASK, "--mode", mode)["session"]
                saved = self.output("answer", session, "--file", str(self.file))
                self.assertNotIn("--anonymous", saved)
                self.assertIn(f"blind reveal {session}", saved)
                with self.assertRaises(ValueError):
                    self.command("reveal", session, "--anonymous")
                full = self.command("reveal", session)
                self.assertNotIn("pair", full)
                self.assertEqual(full["reading"]["mode"], mode)
                self.assertEqual(full["paper"]["related"][0]["title"], "SPOILER-1308.608")

    def test_legacy_open_pair_keeps_full_reveal_only(self):
        session = "0123456789abcdef"
        folder = self.base / session
        folder.mkdir()
        prompt = "Open review with SPOILER\n"
        (folder / "prompt.txt").write_bytes(prompt.encode())
        blind.save(folder, "session.json", dict(session=session, mode="open", key=DOI, readers=["A", "B"],
                                                prompt=prompt, prompt_sha256=blind.digest(prompt.encode())))
        for reader in ("A", "B"):
            saved = self.output("answer", session, "--reader", reader, "--file", str(self.file))
            self.assertNotIn("--anonymous", saved)
        with self.assertRaisesRegex(ValueError, "--anonymous"):
            self.command("reveal", session, "--anonymous")
        full = self.command("reveal", session)
        self.assertEqual(full["reading"]["prompt"], prompt)
        self.assertEqual([row["reader"] for row in full["answers"]], ["A", "B"])
        self.assertNotIn("pair", full)

    def test_directed_and_open(self):
        question = "Can you reconstruct Table 1?"
        directed = self.command("start", DOI, "--mode", "directed", "--question", question)
        self.assertIn(question, directed["prompt"])
        self.assertNotIn("SPOILER", directed["prompt"])
        self.assertIn("SPOILER", self.command("start", TASK, "--mode", "open")["prompt"])
        with self.assertRaises(ValueError):
            self.command("start", TASK, "--mode", "directed")
        with self.assertRaises(ValueError):
            self.command("start", TASK, "--question", question)
        with self.assertRaises(ValueError):
            self.command("start", TASK, "--track", "wave")

    def test_local_list_and_no_matches(self):
        private = self.base / "private.txt"
        private.write_text("arXiv:2301.00001v2\nSECRET-NOTE", encoding="utf-8")
        d = self.command("start", "--list", str(private), "--seed", "test")
        self.assertIn("arxiv.org/abs/2301.00001v2", d["prompt"])
        s = d["session"]
        self.command("answer", s, "--file", str(self.file))
        result = self.command("reveal", s)
        self.assertFalse(result["paper"]["related"])
        self.assertNotIn("SECRET", json.dumps(result))
        self.assertNotIn("private.txt", json.dumps(result))

    def test_no_edits(self):
        s = self.command("start", DOI)["session"]
        with self.assertRaises(ValueError):
            self.command("answer", s, "--reader", "B", "--file", str(self.file))
        self.file.write_bytes(b"  \n")
        with self.assertRaises(ValueError):
            self.command("answer", s, "--file", str(self.file))
        (self.base / s / "prompt.txt").write_text("changed", encoding="utf-8")
        with self.assertRaises(ValueError):
            self.command("reveal", s)
        with self.assertRaises(ValueError):
            self.command("prompt", "../anything")
