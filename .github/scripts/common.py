"""脚本共用的函数：调用 GitHub 接口、发表评论、通知相关作者。"""
import json, os, re, subprocess, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
from page_parts import page, safe
from lib import language, tr, use, word, world

REPO = os.environ.get("REPO", "")


def reply_language(title):
    """只决定 Bot 回复语言。混排时按英文单词计，避免长产品名压过中文动词。"""
    if re.search(r"[\u3040-\u30ff\uac00-\ud7af]", title):
        return "en"
    # 英文标题中引用的中文原文、代码不代表作者使用中文。
    plain = re.sub(r'「[^」]*」|“[^”]*”|"[^"]*"|`[^`]*`', " ", title)
    han = len(re.findall(r"[\u3400-\u9fff]", plain))
    words = len(re.findall(r"[A-Za-z]+", plain))
    if not words:
        return "zh" if han else language(title)
    return "zh" if han >= 2 and han * 2 > words else "en"


def api(path, method="GET", **body):
    r = subprocess.run(["gh", "api", path, "-X", method, *(["--input", "-"] if body else [])], input=json.dumps(body) if body else None, capture_output=True, text=True, encoding="utf-8")
    if r.returncode:
        raise RuntimeError(r.stderr.strip()[:500])
    return json.loads(r.stdout or "null")


def pages(path):
    out, n = [], 1
    while True:
        got = api(f"{path}{'&' if '?' in path else '?'}per_page=100&page={n}")
        out += got
        if len(got) < 100:
            return out
        n += 1


def say(n, text):
    api(f"repos/{REPO}/issues/{n}/comments", "POST", body=text)


def bullets(xs):
    return "\n".join(f"- {safe(x, 400)}" for x in list(dict.fromkeys(xs))[:30])


def url(x):
    return f"https://github.com/{REPO}/blob/main/{page(x)}"


def origin(x):
    """记录来自哪个 PR 或 Issue：优先使用 pr 或 issue 字段，否则取提交标题末尾的编号。"""
    if x.get("pr") or x.get("issue"):
        return int(x.get("pr") or x.get("issue"))
    title = subprocess.run(["git", "log", "--first-parent", "-m", "--diff-filter=A", "--format=%s", "-1", "--", x.path], cwd=ROOT, capture_output=True, text=True).stdout
    m = re.search(r"\(#(\d+)\)\s*$", title)
    return int(m[1]) if m else None


def notify(added, number):
    told, w = {number}, world()
    for a in added:
        x = w.entries[a["id"]]
        for u in dict.fromkeys([x.get("about"), *x.list("uses")]):
            old = w.entries.get(u)
            n = origin(old) if old else None
            if n and n not in told and old.get("by") != x.get("by") and len(told) < 10:
                told.add(n)
                use(reply_language(old.title))  # 通知使用原记录的语言
                said = u == x.get("about")
                zh = f"有新的验证记录，结论为“{w.result(x)}”" if said else "被新的记录引用"
                en = f"has been verified, with the conclusion “{word(w.result(x))}”" if said else "has been cited by a new record"
                say(n, tr(f"记录「{safe(old.name())}」{zh}：[{safe(x.name())}]({url(x)})（#{number}）。\n\n当前状态：{w.status(u)}。",
                          f"The record “{safe(old.name(), 240)}” {en}: [{safe(x.name(), 240)}]({url(x)}) (#{number}).\n\nCurrent status: {word(w.status(u))}."))
