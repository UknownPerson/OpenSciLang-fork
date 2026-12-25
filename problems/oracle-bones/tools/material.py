"""为网页版 AI 提供原始资料：列出所研究的字的全部用例。"""
from evidence import sign_of
from usage import corpus, norm, occurrences


def material(entry):
    sign = sign_of(entry)
    rows = occurrences(corpus()).get(norm(sign), []) if sign else []
    return [f"{piece}「{''.join(line)}」" for piece, line, _ in rows[:80]]
