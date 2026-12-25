"""甲骨文课题的检查程序：核对引用的片号和原文是否存在。

依据的格式：- H7008「□王貞[7b9lf]弗戎于光」：说明
"""
import json, re
from pathlib import Path

DATA = Path(__file__).resolve().parent.parent / "data" / "corpus.json"
_pieces = None


def pieces():
    global _pieces
    if _pieces is None:
        _pieces = {p: ["".join(l) for l in lines] for p, lines in json.loads(DATA.read_text(encoding="utf-8"))}
    return _pieces


def sign_of(rec):
    """记录研究的字：优先使用 sign 字段，否则从标题中识别编号。"""
    if rec.get("sign"):
        return rec.get("sign").strip("[]")
    known = {s for lines in pieces().values() for l in lines for s in re.findall(r"\[([a-z0-9]{5})\]", l)}
    return next((s for s in re.findall(r"(?<![A-Za-z0-9])[a-z0-9]{5}(?![A-Za-z0-9])", rec.title) if s in known), "")


def errors(rec):
    out, good, on_sign = [], 0, 0
    sign = sign_of(rec)
    text = rec.parts.get("依据", "")
    for piece, quote in re.findall(r"\b((?:HD|H)\d+)\s*[「“\"]([^」”\"\n]+)[」”\"]", text):
        if piece not in pieces():
            out.append(f"资料中没有 {piece} 片")
        elif not any(quote.replace(" ", "") in l for l in pieces()[piece]):
            out.append(f"{piece} 中没有「{quote}」这段原文。请照录 usage.py 输出的原文")
        else:
            good += 1
            on_sign += f"[{sign}]" in quote
    if sign and not any(f"[{sign}]" in l for ls in pieces().values() for l in ls):
        out.append(f"资料中没有编号为 [{sign}] 的字")
    total = sum(f"[{sign}]" in l for ls in pieces().values() for l in ls) if sign else 0
    # 研究具体某个字的结果至少需要三条证据；研究方法的结果不要求
    need = 0 if not rec.claim or not sign else 3 if total >= 3 and not rec.get("about") else 1
    if not out and good < need:
        out.append(f"“依据”中至少需要 {need} 条原文证据，当前有 {good} 条。格式：- H7008「□王貞[7b9lf]弗戎于光」：说明")
    if sign and good and not on_sign:
        out.append(f"证据的原文中没有出现 [{sign}]")
    if re.search(r"(已经?|被我们|成功)(证实|破译|释读)", rec.title):
        out.append("标题只能描述用法，不能声称已经释读。释读需要由专业学者判断")
    return out
