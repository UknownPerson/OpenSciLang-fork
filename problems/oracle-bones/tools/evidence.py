"""甲骨文课题的检查程序：核对引用的片号和原文是否存在。

依据的格式：- H7008「□王貞[7b9lf]弗戎于光」：说明
"""
import json, re
from pathlib import Path
from lib import tr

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
            out.append(tr(f"资料中没有 {piece} 片", f"Piece {piece} is not in the data"))
        elif not any(quote.replace(" ", "") in l for l in pieces()[piece]):
            out.append(tr(f"{piece} 中没有「{quote}」这段原文。请照录 usage.py 输出的原文", f"“{quote}” does not appear on {piece}. Copy the original text exactly from the output of usage.py"))
        else:
            good += 1
            on_sign += f"[{sign}]" in quote
    if sign and not any(f"[{sign}]" in l for ls in pieces().values() for l in ls):
        out.append(tr(f"资料中没有编号为 [{sign}] 的字", f"Character [{sign}] is not in the data"))
    total = sum(f"[{sign}]" in l for ls in pieces().values() for l in ls) if sign else 0
    # 研究具体某个字的结果至少需要三条证据；研究方法的结果不要求
    need = 0 if not rec.claim or not sign else 3 if total >= 3 and not rec.get("about") else 1
    if not out and good < need:
        out.append(tr(f"“依据”中至少需要 {need} 条原文证据，当前有 {good} 条。格式：- H7008「□王貞[7b9lf]弗戎于光」：说明",
                      f"“Evidence” needs at least {need} quotation(s) from the inscriptions; found {good}. Format: - H7008「□王貞[7b9lf]弗戎于光」: explanation"))
    if sign and good and not on_sign:
        out.append(tr(f"证据的原文中没有出现 [{sign}]", f"None of the quotations contains [{sign}]"))
    if re.search(r"(已经?|被我们|成功)(证实|破译|释读)|\b(?:we|successfully|now) deciphered\b", rec.title):
        out.append(tr("标题只能描述用法，不能声称已经释读。释读需要由专业学者判断", "The title may only describe usage, not claim a decipherment, which must be judged by specialists"))
    return out
