"""按记录编号查找命题和计算方法。只读取固定名称的 JSON，不执行附件。"""
import hashlib
import json

import claims
from lib import ROOT, tr


def attachment(x):
    return f"problems/{x.problem}/files/{x.id}/claim.json"


def example(x):
    return f"tools/examples/{x.id}/claim.json"


def fingerprint(obj):
    """记录本次复算用的具体定义，不受文件换行、缩进和键顺序影响。"""
    raw = json.dumps(obj, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
    return hashlib.sha256(raw.encode()).hexdigest()


def checked_path(root, relative):
    path = root / relative
    if path.resolve() != root.resolve() / relative:
        raise ValueError(tr("命题文件不支持符号链接", "Links are not supported for claim files"))
    return path


def document(x, root=ROOT):
    if x.hidden or (root / (attachment(x) + ".hidden")).exists():
        return None
    for rel in (attachment(x), example(x)):
        if (root / rel).is_file():
            with checked_path(root, rel).open("rb") as f:
                doc = claims.loads(f.read(claims.MAX_BYTES + 1))
            return doc, rel
    return None


def definition(w, xid, load=document, pin=None, check_pin=False):
    source = w.entries.get(xid)
    if source and not source.hidden:
        found = load(source)
        if found:
            method = found[0].get("method")
            if method and "ref" not in method:
                if check_pin and (pin or found[1] == example(source)) and pin != fingerprint(method):
                    raise ValueError(tr(f"方法指纹缺失或不符。请核对 {xid} 的方法版本和 method.sha256",
                                        f"Missing or mismatched method fingerprint. Check {xid} and method.sha256"))
                return method
    raise ValueError(tr(f"{xid} 未提供可用的独立方法定义", f"No available method definition in {xid}"))


def resolve(w, x, doc, load=document):
    """只允许一步引用，原记录和引用它的记录各自保存输入与测试。"""
    method = doc.get("method")
    if method and "ref" in method:
        ref = method["ref"]
        if ref == x.id or ref not in x.list("uses"):
            raise ValueError(tr(f"请在 uses 中引用另一条定义方法的记录 {ref}",
                                f"Cite a separate record defining the method in uses: {ref}"))
        method = definition(w, ref, load, method.get("sha256"), check_pin=True)
        claims.validate(doc, method)
    return method


def inspect(w, x):
    found = document(x)
    if not found:
        raise ValueError(tr(f"{x.id} 没有可用的 claim.json。可通过 write --from {x.id} 新建后续记录",
                            f"No claim.json available for {x.id}. Start a follow-up with write --from {x.id}"))
    doc, path = found
    method = resolve(w, x, doc)
    source = doc.get("method", {}).get("ref", x.id)
    return dict(id=x.id, path=path, example=path == example(x), claim=doc, claim_sha256=fingerprint(doc),
                method=method, method_id=source if method else None,
                method_sha256=fingerprint(method) if method else None)


def catalog(w, root=ROOT):
    """只扫描可能含有定义的目录。已隐藏的来源不再展示。"""
    paths = [*(root / "problems").glob("*/files/*/claim.json"),
             *(root / "tools/examples").glob("*/claim.json")]
    docs, errors = {}, {}
    for xid in sorted({p.parent.name for p in paths} & w.entries.keys()):
        try:
            item = document(w.entries[xid], root)
            if item:
                docs[xid] = item
        except (ValueError, OSError) as exc:
            errors[xid] = str(exc)
    items = {}
    for xid, (doc, path) in docs.items():
        x = w.entries[xid]
        try:
            resolve(w, x, doc, lambda source: docs.get(source.id))
        except ValueError as exc:
            errors[xid] = str(exc)
            continue
        items[xid] = dict(id=xid, problem=x.problem, author=x.get("by"), title=x.name(),
                          path=path, example=path == example(x), source=doc["source"],
                          statement=doc["statement"], method=doc.get("method"),
                          cases=len(doc.get("cases", [])), mutations=len(doc.get("mutations", [])),
                          formal_goal=doc.get("formal", {}).get("goal"), reused_by=[])
    for item in items.values():
        ref = (item["method"] or {}).get("ref")
        if ref:
            items[ref]["reused_by"].append(item["id"])
    return items, errors


def template(reuse=None, method=None, statement_only=False):
    """生成待填写的命题。引用方法时沿用其输入名，避免误改原定义。"""
    def hint(zh, en):
        return "【" + tr(zh, en) + "】"

    doc = dict(version=1, statement=hint("一条可检验的科学命题", "One testable claim"),
               source=dict(url=hint("原文链接", "Source URL"), version=hint("版次", "Edition"),
                           locator=hint("页码、图表或公式", "Page, table, figure or equation")),
               assumptions=[hint("前提和精度", "Assumptions and precision")],
               falsifier=hint("什么结果能推翻该命题", "What would refute the claim"),
               limitations=[hint("适用范围及未核实的部分", "Scope and missing evidence")])
    if statement_only:
        return doc
    if not reuse:
        method = dict(name=hint("方法名称", "Method name"),
                      description=hint("算法及适用条件", "Algorithm and conditions"),
                      variables={"x": dict(type="rational", unit="1", description=hint("变量含义", "Meaning"))},
                      domain=hint("定义域条件", "Domain condition"),
                      expression=hint("计算表达式", "Expression"), output=dict(type="rational", unit="1"))
    doc["method"] = {"ref": reuse, "sha256": fingerprint(method)} if reuse else method
    doc["cases"] = [dict(name=kind, kind=kind,
                         inputs={k: hint("输入", "Input") for k in method["variables"]},
                         expected=hint("独立得出的预期值", "Independently derived value"))
                    for kind in ("example", "positive", "negative")]
    doc["mutations"] = [dict(name=hint("错误名称", "Fault name"),
                             expression=hint("故意改错的公式", "Deliberately incorrect expression"))]
    doc["formal"] = dict(goal=hint("拟证明的完整命题，含量词", "Proposed theorem with quantifiers"),
                         assumptions=[hint("证明所需的全部假设", "All proof assumptions")])
    return doc
