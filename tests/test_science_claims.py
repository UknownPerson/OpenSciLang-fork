"""用手写数据检查 claim.json 的结构与公式类型，不执行算例。"""
import json, sys, unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
import claims, formulae, lib  # noqa: E402


def claim(**options):
    return dict(version=1, statement="取一半后加倍可恢复原数。",
                source=dict(url="https://example.org/a", locator="Table 1", version="v1"),
                assumptions=["Exact arithmetic"], falsifier="A round trip changes x",
                limitations=["Non-negative inputs only"], **options)


def definition():
    return dict(name="half", description="Divide by two",
                variables={"x": dict(type="integer", unit="1", description="Input")},
                domain="x >= 0", expression="x / 2", output=dict(type="rational", unit="1"))


def full():
    return claim(method=definition(),
                 cases=[dict(name="one", kind="positive", inputs={"x": 1}, expected="1/2", tolerance="0"),
                        dict(name="zero", kind="negative", inputs={"x": 0}, expected=0)],
                 mutations=[dict(name="double", expression="x * 2"),
                            dict(name="same", expression="0.5 * x", equivalent="0.5 = 1/2")],
                 formal=dict(goal="2 * (x / 2) = x", assumptions=["x >= 0"]))


def encode(doc):
    return json.dumps(doc, ensure_ascii=False).encode("utf-8")


class Claims(unittest.TestCase):
    def bad(self, doc, field, method=None):
        with self.assertRaises(ValueError) as err:
            claims.validate(doc, method)
        self.assertIn(field, str(err.exception))

    def test_loads_and_size_in_bytes(self):
        for doc in (claim(), claim(method=definition()), full()):
            self.assertEqual(claims.loads(encode(doc)), doc)
        data = encode(claim()).ljust(65536)
        self.assertEqual(claims.loads(data), claim())
        with self.assertRaisesRegex(ValueError, "64 KiB"):
            claims.loads(data + b" ")

    def test_strict_json(self):
        for data in (None, "{}", b"\xff", b"{", b"null", b"[]", b"{}",
                     b"[" * 1500 + b"]" * 1500, encode(claim()) + b"{}"):
            with self.subTest(data=str(data)[:16]), self.assertRaises(ValueError):
                claims.loads(data)
        for token in (b"1.0", b"1e2", b"-0.0", b"NaN", b"Infinity", b"-Infinity", b"9" * 4000):
            data = encode(full()).replace(b'"x": 1', b'"x": ' + token)
            with self.subTest(token=token[:16]), self.assertRaisesRegex(ValueError, "claim.json"):
                claims.loads(data)

    def test_duplicate_keys_and_language(self):
        self.addCleanup(lib.use, lib.tr("zh", "en"))
        for lang, message in (("zh", "重复"), ("en", "duplicate")):
            lib.use(lang)
            for data in (b'{"version": 1, "version": 1}', br'{"inputs": {"x": 1, "\u0078": 2}}'):
                with self.assertRaisesRegex(ValueError, message):
                    claims.loads(data)

    def test_required_and_unknown_fields(self):
        doc = full()
        method = doc["method"]
        for obj in (doc, doc["source"], doc["formal"], method, method["variables"]["x"],
                    method["output"], doc["cases"][0], doc["mutations"][0]):
            obj["extra"] = 1
            self.bad(doc, "extra")
            del obj["extra"]
            for key in list(obj):
                if key in ("formal", "method", "cases", "mutations", "tolerance"):
                    continue
                with self.subTest(key=key):
                    old = obj.pop(key)
                    self.bad(doc, key)
                    obj[key] = old

    def test_text_and_source(self):
        for value in (None, 1, True, [], "", " \u3000", " x", "x ", "x\ny", "x\ty", "x\0y",
                      "x\x7fy", "x\u0085y", "x\u200by", "x\u202ey", "\ud800", "a【fill in】b", "..."):
            with self.subTest(value=value):
                doc = full()
                doc["source"]["locator"] = value
                self.bad(doc, "source.locator")
        for url in ("data:text/plain,x", "relative", "https://", "https://...", "https://x y", "http://["):
            doc = claim()
            doc["source"]["url"] = url
            self.bad(doc, "source.url")
        for key in ("assumptions", "limitations"):
            for value in ([], "text", {}, [False], ["text", "【待填】"]):
                self.bad(dict(claim(), **{key: value}), key)
        self.bad(claim(formal=dict(goal="P", assumptions=[" "])), "formal.assumptions[0]")

    def test_types_and_empty_structures(self):
        for version in (True, 1.0, 2, "1", [], None):
            self.bad(dict(claim(), version=version), "version")
        for field in ("method", "source", "formal", "cases", "mutations"):
            for value in (None, False, [], {}, [1], "x"):
                with self.subTest(field=field, value=value):
                    self.bad(dict(full(), **{field: value}), field)
        for field in ("variables", "output"):
            for value in (None, [], {}, 1):
                self.bad(claim(method=dict(definition(), **{field: value})), field)
        for value in ([], "real", "boolean"):
            method = definition()
            method["variables"]["x"]["type"] = value
            self.bad(claim(method=method), "variables.x.type")
        self.bad(claim(method=dict(definition(), output=dict(type="float", unit="1"))), "output.type")

    def test_names_and_formula_types_even_without_cases(self):
        for name in ("", "1x", "x y", "x-y", "λ", "abs", "min", "max", "and", "True", "class", "for", 1):
            method = definition()
            method["variables"][name] = method["variables"]["x"]
            self.bad(claim(method=method), "method.variables")
        for key, formula in (("domain", "x"), ("domain", "y > 0"), ("expression", "x > 0"),
                             ("expression", "x +"), ("expression", "f(x)")):
            self.bad(claim(method=dict(definition(), **{key: formula})), "method." + key)
        self.bad(claim(method=dict(definition(), output=dict(type="boolean", unit="1"))), "method.expression")

    def test_no_execution_and_no_rewriting(self):
        doc = full()
        doc["method"]["expression"] = "1 / x"
        doc["cases"].extend([dict(name="in", kind="invalid", inputs={"x": 1}),
                             dict(name="out", kind="boundary", inputs={"x": -1}, expected="0.25")])
        with mock.patch.object(formulae, "evaluate", side_effect=AssertionError):
            self.assertEqual(claims.loads(encode(doc)), doc)

    def test_case_structure_and_numbers(self):
        self.bad(claim(cases=full()["cases"]), "method", definition())
        doc = full()
        sample = doc["cases"][0]
        for key, values in (("kind", ("unknown", [], None)), ("inputs", (None, {}, {"y": 1}, {"x": 1, "y": 0})),
                            ("expected", (None, False, [], 0.5, "1/0", "3e2")),
                            ("tolerance", (None, False, -1, "-1/4", 0.0))):
            for value in values:
                self.bad(dict(doc, cases=[dict(sample, **{key: value})]), key)
        for x in (False, 1.0, None, {}, " ", "1/3", "3.5", 2 ** 600):
            self.bad(dict(doc, cases=[dict(sample, inputs={"x": x})]), "cases[0].inputs.x")
        sample["inputs"]["x"] = "2/2"
        sample["tolerance"] = "0.01"
        claims.validate(doc)
        doc["method"]["output"]["type"] = "integer"
        self.bad(doc, "expected")

    def test_invalid_and_boolean_cases(self):
        sample = dict(name="outside", kind="invalid", inputs={"x": -1})
        doc = claim(method=definition(), cases=[sample])
        claims.validate(doc)
        for key in ("expected", "tolerance"):
            self.bad(dict(doc, cases=[dict(sample, **{key: 0})]), key)
        doc["method"].update(expression="x > 0", output=dict(type="boolean", unit="1"))
        sample.update(kind="example", expected=False, inputs={"x": 0})
        claims.validate(doc)
        for value in (0, "False", "0", [], None):
            self.bad(dict(doc, cases=[dict(sample, expected=value)]), "expected")
        sample["tolerance"] = 0
        self.bad(doc, "tolerance")

    def test_ref_local_then_resolved(self):
        for ref in ("", "Some", "../ref", "a_b", "id\n", 1, None):
            self.bad(claim(method={"ref": ref}), "method.ref")
        self.bad(claim(method=dict(definition(), ref="other")), "method")
        doc = dict(full(), method={"ref": "method-2"})
        self.assertEqual(claims.loads(encode(doc)), doc)
        self.assertIsNone(claims.validate(doc, definition()))
        self.bad(doc, "method", {"ref": "indirect"})
        doc["cases"][0]["inputs"]["x"] = "1/2"
        claims.validate(doc)
        self.bad(doc, "inputs.x", definition())
        method = definition()
        method["variables"]["x"]["type"] = "rational"
        claims.validate(doc, method)
        doc["mutations"][0]["expression"] = "z + 1"
        self.bad(doc, "mutations[0].expression", method)
        doc["cases"][0]["inputs"]["x"] = True
        self.bad(doc, "inputs.x")

    def test_mutation_requirements(self):
        doc = full()
        self.bad(claim(mutations=doc["mutations"]), "cases")
        for case in doc["cases"]:
            self.bad(dict(doc, cases=[case]), "positive")
        for key, values in (("expression", ("y", "x > 2", None)), ("equivalent", (True, "", " ", "【reason】"))):
            for value in values:
                mutation = dict(doc["mutations"][0], **{key: value})
                self.bad(dict(doc, mutations=[mutation]), "mutations[0]." + key)
        for key in ("cases", "mutations"):
            items = doc[key]
            self.bad(dict(doc, **{key: items + [items[0]]}), key + "[2].name")

    def test_count_limits(self):
        method = definition()
        variables = method["variables"]
        for i in range(15):
            variables[f"x{i}"] = variables["x"]
        claims.validate(claim(method=method))
        variables["extra"] = variables["x"]
        self.bad(claim(method=method), "variables")
        for key, limit in (("cases", 64), ("mutations", 16)):
            doc = full()
            items = doc[key]
            items.extend(dict(items[0], name=str(i)) for i in range(limit - 2))
            claims.validate(doc)
            items.append(dict(items[0], name="extra"))
            self.bad(doc, str(limit))


if __name__ == "__main__":
    unittest.main()
