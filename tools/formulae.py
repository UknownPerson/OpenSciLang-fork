"""claim.json 的有界表达式。单行 ASCII，使用 Python 的运算优先级。

数值用十进制整数、小数或除法表示，不支持科学记数法。** 的指数只能是
0 到 8 的整数字面量。abs 取一个数，min/max 至少取两个数。比较用于数值，
True、False 和比较结果可用 and、or、not 组合。逻辑运算和链式比较短路。

表达式最多 512 字符、128 个表达式节点，括号和表达式树各限 32 层。
数值文本最多 320 字符，输入、常量和每步结果的既约分子、分母各限 512 个二进制位。
"""
import ast
import re
from collections.abc import Collection, Mapping
from fractions import Fraction
from typing import NamedTuple

from lib import tr

MAX_LENGTH = 512
MAX_NODES = 128
MAX_DEPTH = 32
MAX_NUMBER = 320
MAX_BITS = 512
MAX_POWER = 8


def _bounded(value):
    if max(value.numerator.bit_length(), value.denominator.bit_length()) > MAX_BITS:
        raise ValueError(tr(f"分子或分母超过 {MAX_BITS} 个二进制位", f"numerator or denominator exceeds {MAX_BITS} bits"))
    return value


def number(value):
    """只接受整数和十进制整数、小数、分数文本。禁止向 Fraction 传入指数。"""
    if type(value) is int:
        return _bounded(Fraction(value))
    if type(value) is str and len(value) > MAX_NUMBER:
        raise ValueError(tr(f"数值文本最多 {MAX_NUMBER} 字符", f"number text exceeds {MAX_NUMBER} characters"))
    if type(value) is not str or not re.fullmatch(r"[+-]?(?:[0-9]+(?:/[0-9]+|\.[0-9]*)?|\.[0-9]+)", value):
        raise ValueError(tr("需要整数或十进制数、分数文本", "expected an integer or a decimal or fraction string"))
    try:
        return _bounded(Fraction(value))
    except ZeroDivisionError:
        raise ValueError(tr("分母不能为零", "zero denominator")) from None


class _Expr(NamedTuple):
    op: str
    args: tuple
    boolean: bool = False


_BINARY = {ast.Add: "+", ast.Sub: "-", ast.Mult: "*", ast.Div: "/", ast.Pow: "**"}
_UNARY = {ast.UAdd: "+", ast.USub: "-", ast.Not: "not"}
_COMPARE = {ast.Lt: "<", ast.LtE: "<=", ast.Eq: "==", ast.NotEq: "!=", ast.Gt: ">", ast.GtE: ">="}


def parse(text, names):
    """检查整棵树（包括短路分支），只保留白名单中的运算和数据。"""
    if type(text) is not str or len(text) > MAX_LENGTH or not re.fullmatch(r"[a-zA-Z0-9_ \t.,()+*/<>=!-]+", text):
        raise ValueError(tr(f"表达式须为单行 ASCII 算式，最多 {MAX_LENGTH} 字符",
                            f"expected a single-line ASCII formula of at most {MAX_LENGTH} characters"))
    # 部分 Python 版本会把 1and 等写法当作两个合法的词，仅发出警告。
    if re.search(r"\b[0-9]+\.?[a-zA-Z_]", text):
        raise ValueError(tr("只支持简单十进制数，数字和关键字间需加空格",
                            "use plain decimals and separate numbers from keywords with spaces"))
    if not isinstance(names, Collection) or isinstance(names, (str, bytes, bytearray)):
        raise ValueError(tr("需要变量名集合", "expected a collection of variable names"))
    text = text.strip()
    level = 0
    for char in text:  # 多余的括号在 AST 中不可见
        level += (char == "(") - (char == ")")
        if not 0 <= level <= MAX_DEPTH:
            raise ValueError(tr("括号不匹配或嵌套过深", "unmatched or too deeply nested parentheses"))
    try:
        root = ast.parse(text, mode="eval").body
    except (SyntaxError, ValueError, RecursionError, OverflowError):
        raise ValueError(tr("表达式语法错误", "invalid formula syntax")) from None

    count = 0

    def visit(node, depth=1):
        nonlocal count
        count += 1
        if count > MAX_NODES or depth > MAX_DEPTH:
            raise ValueError(tr("表达式节点过多或嵌套过深", "too many formula nodes or too much nesting"))

        def child(item, boolean=False):
            expr = visit(item, depth + 1)
            if expr.boolean != boolean:
                raise ValueError(tr("数值和布尔值不能混用", "cannot mix numbers and booleans"))
            return expr

        if isinstance(node, ast.Constant):
            if type(node.value) is bool:
                return _Expr("literal", (node.value,), True)
            # 直接读原文，避免 AST 中的浮点舍入。单行 ASCII 的字节偏移就是字符偏移。
            return _Expr("literal", (number(text[node.col_offset:node.end_col_offset]),))
        if isinstance(node, ast.Name):
            if node.id not in names:
                raise ValueError(tr(f"未声明的变量 {node.id}", f"undeclared variable {node.id}"))
            return _Expr("name", (node.id,))
        if isinstance(node, ast.UnaryOp) and type(node.op) in _UNARY:
            logical = isinstance(node.op, ast.Not)
            return _Expr(_UNARY[type(node.op)], (child(node.operand, logical),), logical)
        if isinstance(node, ast.BinOp) and type(node.op) in _BINARY:
            if isinstance(node.op, ast.Pow) and not (
                    isinstance(node.right, ast.Constant) and type(node.right.value) is int
                    and 0 <= node.right.value <= MAX_POWER):
                raise ValueError(tr(f"指数只能是 0 到 {MAX_POWER} 的整数字面量",
                                    f"exponent must be an integer literal from 0 to {MAX_POWER}"))
            return _Expr(_BINARY[type(node.op)], (child(node.left), child(node.right)))
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and not node.keywords:
            name = node.func.id
            if (name == "abs" and len(node.args) == 1) or (name in ("min", "max") and len(node.args) >= 2):
                return _Expr(name, tuple(child(arg) for arg in node.args))
        if isinstance(node, ast.Compare) and all(type(op) in _COMPARE for op in node.ops):
            ops = tuple(_COMPARE[type(op)] for op in node.ops)
            return _Expr("compare", (ops, child(node.left), tuple(child(arg) for arg in node.comparators)), True)
        if isinstance(node, ast.BoolOp) and isinstance(node.op, (ast.And, ast.Or)):
            op = "and" if isinstance(node.op, ast.And) else "or"
            return _Expr(op, tuple(child(arg, True) for arg in node.values), True)
        raise ValueError(tr("不支持的运算或调用", "unsupported operation or call"))

    return visit(root)


def _compare(op, a, b):
    if op == "<":
        return a < b
    if op == "<=":
        return a <= b
    if op == "==":
        return a == b
    if op == "!=":
        return a != b
    if op == ">":
        return a > b
    return a >= b


def evaluate(parsed, inputs):
    """用变量名到 Fraction 的映射求值，返回 Fraction 或 bool。"""
    if type(parsed) is not _Expr or not isinstance(inputs, Mapping):
        raise ValueError(tr("需要已解析的表达式和输入映射", "expected a parsed formula and an input mapping"))

    def run(expr):
        op, args = expr.op, expr.args
        if op == "literal":
            return args[0]
        if op == "name":
            key = args[0]
            value = inputs.get(key)
            if type(value) is not Fraction:
                raise ValueError(tr(f"变量 {key} 缺少有理数输入", f"missing rational input for {key}"))
            return _bounded(value)
        if op == "and":
            return all(run(arg) for arg in args)
        if op == "or":
            return any(run(arg) for arg in args)
        if op == "compare":
            ops, first, rest = args
            a = run(first)
            for cmp, arg in zip(ops, rest):
                b = run(arg)
                if not _compare(cmp, a, b):
                    return False
                a = b
            return True
        if op == "min":
            return min(run(arg) for arg in args)
        if op == "max":
            return max(run(arg) for arg in args)
        a = run(args[0])
        if op == "not":
            return not a
        if op == "abs":
            return abs(a)
        if len(args) == 1:
            return -a if op == "-" else a
        b = run(args[1])
        if op == "+":
            return _bounded(a + b)
        if op == "-":
            return _bounded(a - b)
        if op == "*":
            return _bounded(a * b)
        if op == "/":
            if not b:
                raise ValueError(tr("除数不能为零", "division by zero"))
            return _bounded(a / b)
        if op == "**":
            result = Fraction(1)
            for _ in range(b.numerator):
                result = _bounded(result * a)
            return result
        raise ValueError(tr("不支持的运算", "unsupported operation"))

    return run(parsed)
