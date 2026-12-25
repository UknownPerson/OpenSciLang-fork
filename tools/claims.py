"""读取并校验 claim.json v1。只解析公式，定义域和计算结果由回放检查。"""
import json, keyword, re, unicodedata
from urllib.parse import urlsplit

import formulae
from lib import tr

MAX_BYTES = 64 * 1024
NUMERIC = ("integer", "rational")
KINDS = ("example", "positive", "negative", "boundary", "invalid")


def _fail(path, zh, en):
    raise ValueError(f"{path}: {tr(zh, en)}")


def _unique(pairs):
    obj = {}
    for key, value in pairs:
        if key in obj:
            _fail("claim.json", f"重复的键 {key[:80]!r}", f"duplicate key {key[:80]!r}")
        obj[key] = value
    return obj


def _float(token):
    _fail("claim.json", f"不允许浮点数 {token[:32]}，请用引号包住小数或分数",
          f"floating-point value {token[:32]} is forbidden, quote decimals or fractions")


def _integer(token):
    # 在 int 转换前限长，包括 Python 尚未内置此限制的版本。
    limit = formulae.MAX_NUMBER
    if len(token) > limit:
        _fail("claim.json", f"JSON 整数字面值最多 {limit} 字符", f"JSON integer literal exceeds {limit} characters")
    return int(token)


def loads(data: bytes) -> dict:
    """严格读取 UTF-8 JSON 并校验本地可知的字段。引用解析后再调用 validate。"""
    if not isinstance(data, bytes):
        _fail("claim.json", "需要 UTF-8 字节串", "expected UTF-8 bytes")
    if len(data) > MAX_BYTES:
        _fail("claim.json", "文件超过 64 KiB", "file exceeds 64 KiB")
    try:
        doc = json.loads(data.decode("utf-8"), object_pairs_hook=_unique,
                         parse_int=_integer, parse_float=_float, parse_constant=_float)
    except UnicodeDecodeError as err:
        _fail("claim.json", f"第 {err.start + 1} 字节不是 UTF-8", f"invalid UTF-8 at byte {err.start + 1}")
    except json.JSONDecodeError as err:
        _fail("claim.json", f"JSON 格式错误，第 {err.lineno} 行第 {err.colno} 列",
              f"invalid JSON at line {err.lineno}, column {err.colno}: {err.msg}")
    except RecursionError:
        _fail("claim.json", "JSON 嵌套过深", "JSON nesting too deep")
    validate(doc)
    return doc


def _fields(obj, path, required, optional=()):
    if not isinstance(obj, dict):
        _fail(path, "应为对象", "expected an object")
    for key in obj:
        if not isinstance(key, str):
            _fail(path, "键必须是字符串", "keys must be strings")
        if key not in required and key not in optional:
            _fail(path, f"未知字段 {key[:80]!r}", f"unknown field {key[:80]!r}")
    for key in required:
        if key not in obj:
            _fail(path, f"缺少字段 {key}", f"missing field {key}")


def _text(value, path):
    if not isinstance(value, str) or not value.strip():
        _fail(path, "应为非空文本", "expected non-blank text")
    if value != value.strip():
        _fail(path, "首尾不能有空白", "remove leading or trailing whitespace")
    if any(unicodedata.category(c) in ("Cc", "Cf", "Cs", "Zl", "Zp") for c in value):
        _fail(path, "含控制字符或不可见字符", "control or invisible character")
    if re.search(r"【[^【】]*】", value) or value in ("...", "…", "TODO", "TBD"):
        _fail(path, "请填写模板占位符", "unfilled template placeholder")
    return value


def _items(items, path, limit=None):
    if not isinstance(items, list) or not items:
        _fail(path, "应为非空数组", "expected a non-empty array")
    if limit and len(items) > limit:
        _fail(path, f"最多 {limit} 项", f"at most {limit} items")
    for i, item in enumerate(items):
        yield item, f"{path}[{i}]"


def _texts(items, path):
    for item, at in _items(items, path):
        _text(item, at)


def _choice(value, path, choices):
    if value not in choices:
        options = ", ".join(choices)
        _fail(path, f"应为以下值之一：{options}", f"expected one of {options}")


def _source(source):
    keys = ("url", "locator", "version")
    _fields(source, "source", keys)
    for key in keys:
        _text(source[key], "source." + key)
    url = source["url"]
    try:
        parsed = urlsplit(url)
        if (parsed.scheme in ("http", "https") and parsed.hostname and parsed.hostname.strip(".")
                and not re.search(r"[\s\\]", url) and parsed.port != 0):
            return
    except ValueError:
        pass
    _fail("source.url", "请提供完整的 HTTP(S) 链接", "expected an absolute HTTP(S) URL")


def _variables(values, path):
    if not isinstance(values, dict) or not 1 <= len(values) <= 16:
        _fail(path, "应为包含 1 至 16 个变量的对象", "expected an object with 1 to 16 variables")
    for name in values:
        if not isinstance(name, str):
            _fail(path, "变量名须为字符串", "variable names must be strings")
        if not name.isascii() or not name.isidentifier() or keyword.iskeyword(name) or name in ("abs", "min", "max"):
            _fail(path, f"变量名 {name[:80]!r} 须为非保留的 ASCII 标识符",
                  f"invalid variable {name[:80]!r}, expected a non-reserved ASCII identifier")


def _parse(text, path, method, domain=False):
    _text(text, path)
    if method is None:
        return
    try:
        parsed = formulae.parse(text, method["variables"])
    except ValueError as err:
        raise ValueError(f"{path}: {err}") from err
    if domain and not parsed.boolean:
        _fail(path, "定义域须返回布尔值", "domain must return a boolean")
    if not domain and parsed.boolean != (method["output"]["type"] == "boolean"):
        _fail(path, "表达式类型与 method.output.type 不符", "formula type disagrees with method.output.type")


def _definition(method):
    _fields(method, "method", ("name", "description", "variables", "domain", "expression", "output"))
    for key in ("name", "description"):
        _text(method[key], "method." + key)
    variables = method["variables"]
    _variables(variables, "method.variables")
    for name, spec in variables.items():
        path = "method.variables." + name
        _fields(spec, path, ("type", "unit", "description"))
        _choice(spec["type"], path + ".type", NUMERIC)
        _text(spec["unit"], path + ".unit")
        _text(spec["description"], path + ".description")
    output = method["output"]
    _fields(output, "method.output", ("type", "unit"))
    _choice(output["type"], "method.output.type", NUMERIC + ("boolean",))
    _text(output["unit"], "method.output.unit")
    _parse(method["domain"], "method.domain", method, domain=True)
    _parse(method["expression"], "method.expression", method)


def _number(value, path, kind=None):
    try:
        number = formulae.number(value)
    except ValueError as err:
        raise ValueError(f"{path}: {err}") from err
    if kind == "integer" and number.denominator != 1:
        _fail(path, "应为整数", "expected an integer")
    return number


def _named(items, path, limit, required, optional):
    seen = set()
    for item, at in _items(items, path, limit):
        _fields(item, at, ("name", *required), optional)
        name = _text(item["name"], at + ".name")
        if name in seen:
            _fail(at + ".name", "名称重复", "duplicate name")
        seen.add(name)
        yield item, at


def _case(case, path, method):
    _choice(case["kind"], path + ".kind", KINDS)
    inputs = case["inputs"]
    _variables(inputs, path + ".inputs")
    if method and inputs.keys() != method["variables"].keys():
        _fail(path + ".inputs", "输入须与方法的变量一一对应", "inputs must match method.variables exactly")
    for name, value in inputs.items():
        kind = method["variables"][name]["type"] if method else None
        _number(value, path + ".inputs." + name, kind)
    if case["kind"] == "invalid":
        if "expected" in case or "tolerance" in case:
            _fail(path, "invalid 不能有 expected 或 tolerance", "invalid cases forbid expected and tolerance")
        return
    if "expected" not in case:
        _fail(path, "缺少 expected", "missing expected")
    expected = case["expected"]
    output = method["output"]["type"] if method else None
    if output == "boolean" or (output is None and isinstance(expected, bool)):
        if not isinstance(expected, bool):
            _fail(path + ".expected", "应为布尔值", "expected a boolean")
        if "tolerance" in case:
            _fail(path + ".tolerance", "布尔值不能指定误差", "no tolerance for booleans")
    else:
        _number(expected, path + ".expected", output)
        if "tolerance" in case and _number(case["tolerance"], path + ".tolerance") < 0:
            _fail(path + ".tolerance", "误差不能为负", "tolerance must be non-negative")


def validate(doc, method=None) -> None:
    """method 仅用于补全直接引用的定义。未解析的引用先检查本地结构。"""
    _fields(doc, "claim", ("version", "statement", "source", "assumptions", "falsifier", "limitations"),
            ("method", "cases", "mutations", "formal"))
    if type(doc["version"]) is not int or doc["version"] != 1:
        _fail("version", "应为整数 1", "expected integer 1")
    _text(doc["statement"], "statement")
    _source(doc["source"])
    _texts(doc["assumptions"], "assumptions")
    _text(doc["falsifier"], "falsifier")
    _texts(doc["limitations"], "limitations")
    if "formal" in doc:
        formal = doc["formal"]
        _fields(formal, "formal", ("goal", "assumptions"))
        _text(formal["goal"], "formal.goal")
        _texts(formal["assumptions"], "formal.assumptions")

    if "method" in doc:
        local = doc["method"]
        if isinstance(local, dict) and "ref" in local:
            _fields(local, "method", ("ref",), ("sha256",))
            if not re.fullmatch("[a-z0-9][a-z0-9-]{1,90}", _text(local["ref"], "method.ref")):
                _fail("method.ref", "记录编号须符合 [a-z0-9-]+", "record ID must match [a-z0-9-]+")
            if "sha256" in local and not re.fullmatch("[0-9a-f]{64}", _text(local["sha256"], "method.sha256")):
                _fail("method.sha256", "方法指纹应为 64 位小写十六进制", "expected 64 lowercase hex digits")
            if method is not None:
                _definition(method)
        else:
            _definition(local)
            method = local
    if "cases" in doc:
        if "method" not in doc:
            _fail("cases", "算例需要 method", "cases require method")
        for case, path in _named(doc["cases"], "cases", 64, ("kind", "inputs"), ("expected", "tolerance")):
            _case(case, path, method)
    if "mutations" in doc:
        if not {"positive", "negative"} <= {c["kind"] for c in doc.get("cases", [])}:
            _fail("mutations", "cases 须同时包含 positive 和 negative 算例", "requires positive and negative cases")
        for mutation, path in _named(doc["mutations"], "mutations", 16, ("expression",), ("equivalent",)):
            _parse(mutation["expression"], path + ".expression", method)
            if "equivalent" in mutation:
                _text(mutation["equivalent"], path + ".equivalent")
