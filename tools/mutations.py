"""给已验证的方法生成单个运算符替换的错误变体。"""
import tokenize
from collections.abc import Mapping, Sequence
from io import StringIO

import formulae
from lib import tr


_LIMIT = 16
_SWAP = {
    "+": "-", "-": "+", "*": "/", "/": "*",
    "<": "<=", "<=": "<", ">": ">=", ">=": ">",
    "==": "!=", "!=": "==", "and": "or", "or": "and",
}


def generate(method, existing=()) -> list[dict]:
    """从左到右生成新变体，连同 existing 最多 16 条。非法输入引发 ValueError。"""
    if not isinstance(method, Mapping):
        raise ValueError(tr("需要方法定义", "expected a method definition"))
    if not isinstance(existing, Sequence) or isinstance(existing, (str, bytes, bytearray)):
        raise ValueError(tr("需要已有变体序列", "expected a sequence of mutations"))
    text = method.get("expression")
    variables = method.get("variables")
    seen = {formulae.parse(text, variables)}
    remaining = _LIMIT - len(existing)
    if remaining <= 0:
        return []

    names = set()
    for item in existing:
        if not isinstance(item, Mapping) or not isinstance(item.get("name"), str) or not item["name"].strip():
            raise ValueError(tr("已有变体须有名称", "expected a named mutation"))
        names.add(item["name"])
        seen.add(formulae.parse(item.get("expression"), variables))

    result = []
    serial = 1
    for token in tokenize.generate_tokens(StringIO(text).readline):
        replacement = _SWAP.get(token.string)
        if replacement is None:
            continue
        # 单行原文按列切片，保留小数的全部位数，** 是单独的词元。
        candidate = text[:token.start[1]] + replacement + text[token.end[1]:]
        try:
            parsed = formulae.parse(candidate, variables)
        except ValueError:
            # 替换可能使长度或表达式树超过限制。
            continue
        if parsed in seen:
            continue
        seen.add(parsed)
        while f"auto-{serial}" in names:
            serial += 1
        result.append(dict(name=f"auto-{serial}", expression=candidate))
        serial += 1
        if len(result) == remaining:
            break
    return result
