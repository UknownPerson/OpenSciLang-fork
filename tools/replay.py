"""按已校验的算例回放方法，并检查人工替换的计算表达式。"""
from fractions import Fraction

import formulae
from lib import tr


def _json(value):
    """分数约成最简形式，保留整数、布尔值和空值。"""
    if isinstance(value, Fraction):
        return value.numerator if value.denominator == 1 else str(value)
    return value


def _check_output(value, kind):
    if isinstance(value, bool) != (kind == "boolean") or (kind == "integer" and value.denominator != 1):
        raise ValueError(tr(f"输出类型应为 {kind}", f"expected output type {kind}"))


def _matches(value, expected, tolerance):
    if isinstance(expected, bool):
        return value is expected
    return abs(value - expected) <= tolerance


def _cases(cases, method):
    domain = formulae.parse(method["domain"], method["variables"])
    expression = formulae.parse(method["expression"], method["variables"])
    rows, probes = [], []
    for case in cases:
        inputs = {k: formulae.number(v) for k, v in case["inputs"].items()}
        expected = case.get("expected")
        if expected is not None and not isinstance(expected, bool):
            expected = formulae.number(expected)
        tolerance = formulae.number(case.get("tolerance", 0))
        row = dict(name=case["name"], kind=case["kind"],
                   inputs={k: _json(v) for k, v in inputs.items()},
                   expected=_json(expected), actual=None, passed=False, error=None)
        if "tolerance" in case:
            row["tolerance"] = _json(tolerance)
        rows.append(row)
        try:
            inside = formulae.evaluate(domain, inputs)
            if not isinstance(inside, bool):
                raise ValueError(tr("定义域必须返回布尔值", "domain must return a boolean"))
            if case["kind"] == "invalid":
                if inside:
                    raise ValueError(tr("invalid 算例落在定义域内", "invalid case is in the domain"))
            else:
                if not inside:
                    raise ValueError(tr("输入超出定义域", "input is outside the domain"))
                value = formulae.evaluate(expression, inputs)
                row["actual"] = _json(value)
                _check_output(value, method["output"]["type"])
                probes.append((case["name"], inputs, expected, tolerance, value))
                if not _matches(value, expected, tolerance):
                    raise ValueError(tr("结果与预期不符", "result does not match expectation"))
            row["passed"] = True
        except (ValueError, ArithmeticError) as exc:
            row["error"] = str(exc)
    return rows, probes


def _controls(cases, method) -> bool:
    """严格模式只看正反对照。两组输入不能重叠，布尔输出还须覆盖真和假。"""
    groups = {"positive": set(), "negative": set()}
    truths = set()
    for row in cases:
        if row["kind"] not in groups:
            continue
        # _cases 已将数值约成最简形式，按变量名比较，不依赖输入字段的顺序。
        groups[row["kind"]].add(tuple(sorted(row["inputs"].items())))
        if isinstance(row["actual"], bool):
            truths.add(row["actual"])
    positive, negative = groups["positive"], groups["negative"]
    if not positive or not negative or not positive.isdisjoint(negative):
        return False
    return method["output"]["type"] != "boolean" or len(truths) == 2


def _mutation(mutation, method, probes, baseline_passed):
    row = dict(name=mutation["name"], status="skipped", detected_by=[])
    declared = "equivalent" in mutation
    if declared:
        row["equivalent"] = mutation["equivalent"]
    if not probes or (not baseline_passed and not declared):
        return row
    try:
        expression = formulae.parse(mutation["expression"], method["variables"])
    except ValueError as exc:
        row.update(status="invalid", error=str(exc))
        return row

    differences, errors = [], []
    for name, inputs, expected, tolerance, original in probes:
        try:
            value = formulae.evaluate(expression, inputs)
            _check_output(value, method["output"]["type"])
        except (ValueError, ArithmeticError) as exc:
            # 原方法在此处有值，声称等价的表达式求值失败本身就是反例。
            errors.append(f"{name}: {exc}")
            if not declared:
                break
            differences.append(name)
            continue
        if declared:
            if value != original:
                differences.append(name)
        elif not _matches(value, expected, tolerance):
            differences.append(name)

    if declared and differences:
        row["conflicts"] = differences
    if errors:
        row.update(status="invalid", error="; ".join(errors))
    else:
        row["detected_by"] = differences
        if declared:
            row["status"] = "conflict" if differences else "equivalent"
        else:
            row["status"] = "detected" if differences else "survived"
    return row


def strict_passed(report, *, auto_mutate=False):
    counts = report["summary"]
    return (report["passed"] and report["controls"] and counts["detected"] > 0
            and not counts["invalid"] and not counts["survived"]
            and (not auto_mutate or counts["generated"] > 0))


def run(doc, method, *, auto_mutate=False) -> dict:
    """method 是解引用后的完整定义。无算例不算通过，无可计分注入时检出率为空。"""
    cases, probes = _cases(doc["cases"], method) if doc.get("cases") else ([], [])
    baseline_passed = bool(cases) and all(row["passed"] for row in cases)
    supplied = doc.get("mutations", [])
    mutations = [_mutation(m, method, probes, baseline_passed) for m in supplied]
    if auto_mutate:
        from mutations import generate
        if not {"positive", "negative"} <= {row["kind"] for row in cases}:
            raise ValueError(tr("自动注入需要正、反对照用例",
                                "Automatic mutation testing requires positive and negative controls"))
        generated = generate(method, supplied)
        for m in generated:
            row = _mutation(m, method, probes, baseline_passed)
            row.update(generated=True, expression=m["expression"])
            mutations.append(row)
    summary = {status: sum(row["status"] == status for row in mutations)
               for status in ("detected", "survived", "equivalent", "invalid")}
    summary["conflicts"] = sum(bool(row.get("conflicts")) for row in mutations)
    if auto_mutate:
        summary["generated"] = len(generated)
    scored = summary["detected"] + summary["survived"]
    rate = _json(Fraction(summary["detected"], scored)) if scored else None
    return dict(passed=baseline_passed and not summary["conflicts"], baseline_passed=baseline_passed,
                controls=_controls(cases, method), cases=cases, mutations=mutations, summary=summary, rate=rate)
