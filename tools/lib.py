"""读取研究记录，计算记录之间的关系和验证状态。只使用 Python 标准库。

每条记录是一个文件：problems/课题/entries/编号.md，附件位于 problems/课题/files/编号/。
记录之间有三种关系：from（后续研究）、uses（引用）、about + result（验证）。
"""
import json, re, subprocess
from collections import OrderedDict
from functools import cached_property
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CONFIG = json.loads((ROOT / "community.json").read_text(encoding="utf-8"))
RESULTS = {"holds": "结果一致", "fails": "结果不一致", "partly": "部分一致", "replaces": "更新版本"}
DECIDED = {"human", "ai"}
UNVERIFIED = "未经他人验证"
# 小节的旧名称，读取时统一换成现在的名称
RENAMED = {"做了什么": "研究过程", "没把握的地方": "不确定之处", "缺口": "待解决", "约定": "研究要求", "不沿用什么": "排除的记录"}
# 小节、状态和验证结果的英文名称。程序内部使用中文名称，读取时两种都接受
SECTIONS = {"研究过程": "Method", "依据": "Evidence", "不确定之处": "Uncertainties", "待解决": "Open problems", "背景": "Background", "研究要求": "Requirements",
            "排除的记录": "Excluded records", "研究目标": "Goals", "判断标准": "Criteria", "资料来源": "Sources", "试运行说明": "Trial status", "示例": "Examples"}
RENAMED.update({en.lower(): zh for zh, en in SECTIONS.items()})
WORDS = {"标题": "Title", "复核": "replication", "反例": "counterexample", "提案": "proposal", "未得到结论": "no conclusion",
         "已隐藏": "hidden", "隐私": "personal information", "违法内容": "illegal content", "广告": "advertising", "编造的结果": "fabricated results", "诱导 AI 执行操作": "tries to make AI assistants perform actions",
         "结果一致": "results agree", "结果不一致": "results disagree", "部分一致": "results partly agree", "更新版本": "updated version", "解决了该问题": "problem solved",
         "未经他人验证": "not verified by others", "已验证，结果一致": "verified, results agree", "已验证，结果不一致": "verified, results disagree", "已验证，结论有分歧": "verified, conclusions differ",
         "待研究": "open", "研究中": "in progress", "已解决": "solved", "已有更新版本": "superseded by an updated version", "，依据待复查": "; evidence needs review"}
LANGS = ("zh", "en")
_lang = "en"
ENTRY_PATH = re.compile(r"problems/([a-z0-9-]+)/entries/([a-z0-9][a-z0-9-]{1,90})\.md")
FILE_PATH = re.compile(r"problems/([a-z0-9-]+)/files/([^/]+)/(.+)", re.S)
IMAGES = {".png", ".jpg", ".jpeg", ".gif", ".webp", ".svg"}
STAMPED = re.compile(r"(\d{8}-\d{6})-([a-z0-9-]+?)-[0-9a-f]{4}")


def use(lang):
    """设定输出语言。"""
    global _lang
    _lang = lang if lang in LANGS else "en"
    return _lang


def tr(zh, en):
    """按当前语言返回文字。两种语言写在一起，便于同时修改。"""
    return en if _lang == "en" else zh


def word(zh):
    """小节、状态和验证结果的显示名称。"""
    if _lang == "zh" or not zh:
        return zh
    tail = "，依据待复查"
    if zh.endswith(tail) and zh != tail:
        return word(zh[:-len(tail)]) + WORDS[tail]
    return SECTIONS.get(zh) or WORDS.get(zh, zh)


def saved():
    """hub.py start --lang 保存的语言。"""
    r = subprocess.run(["git", "config", "--local", "hub.lang"], cwd=ROOT, capture_output=True, text=True)
    return r.stdout.strip()


def language(text):
    """根据标题判断使用中文还是英文与作者沟通。英文标题可以包含少量汉字，中文以外的语言使用英文。"""
    if re.search(r"[\u3040-\u30ff\uac00-\ud7af]", text):
        return "en"
    return "zh" if 4 * len(re.findall(r"[\u3400-\u9fff]", text)) > len(re.findall(r"[A-Za-z]", text)) else "en"


# 从其他仓库搬入的记录可以注明类型
KINDS = ("复核", "反例", "提案", "未得到结论")
# 维护者可以隐藏记录的原因，与 RULES.md 的底线第 1 条一致。hide 命令可以使用英文代号
REASONS = {"privacy": "隐私", "illegal": "违法内容", "advertising": "广告", "fabricated": "编造的结果", "ai-instructions": "诱导 AI 执行操作"}
# 代码块的起始行，可以位于列表或引用中
FENCE = re.compile(r"((?:\s|>|[-*+]\s|\d+[.)]\s)*)(`{3,}(?=[^`]*$)|~{3,})")


def code_blocks(text):
    """按代码块切分，返回 [(起始行的匹配结果, 各行, 是否有结束行)]。普通文字的匹配结果为 None。"""
    lines, out, i, never = text.split("\n"), [], 0, {}
    while i < len(lines):
        m, stop = FENCE.match(lines[i]), None
        # 某种标记已确定没有结束行时，后面同样或更长的标记也没有，不再重复查找
        if m and len(m[2]) < never.get(m[2][0], 10**9):
            end = re.compile(rf"[\s>]*{re.escape(m[2][0])}{{{len(m[2])},}}[ \t]*")
            stop = next((j for j in range(i + 1, len(lines)) if end.fullmatch(lines[j])), None)
            if not stop:
                never[m[2][0]] = len(m[2])
        if m:
            out.append((m, lines[i:stop + 1] if stop else [lines[i]], bool(stop)))
        elif out and not out[-1][0]:
            out[-1][1].append(lines[i])
        else:
            out.append((None, [lines[i]], False))
        i = stop + 1 if stop else i + 1
    return out


def code_lines(text):
    """逐行标明是否属于代码块（含首尾的标记行）。返回 ([(行, 是否代码)], 补上的结束行)。
    没有结束的代码块按普通文字处理，并给出结束行；其他情况结束行为空。"""
    blocks = code_blocks(text)
    first = next((m for m, _, closed in blocks if m and not closed), None)
    return [(x, closed) for _, lines, closed in blocks for x in lines], re.sub(r"[^\s>]", " ", first[1]) + first[2] if first else ""


def parse(text):
    """两行 --- 之间是“字段: 值”，方括号表示列表；其后是正文。"""
    m = re.match(r"---\r?\n(.*?)\r?\n---\r?\n(.*)", text, re.S)
    if not m:
        raise ValueError(tr("文件开头缺少由两行 --- 包围的字段", "the file must start with fields enclosed by two lines of ---"))
    head = OrderedDict()
    for line in m[1].splitlines():
        line = re.sub(r"(^|\s)#.*$", "", line).rstrip()
        if not line.strip():
            continue
        if ":" not in line:
            raise ValueError(tr(f"无法识别这一行：{line}", f"cannot read this line: {line}"))
        k, v = line.split(":", 1)
        v = v.strip()
        if v.startswith("["):
            if not v.endswith("]"):
                raise ValueError(tr(f"{k.strip()} 的方括号没有闭合", f"the brackets of {k.strip()} are not closed"))
            v = [x.strip().strip("\"'") for x in v[1:-1].split(",") if x.strip()]
        head[k.strip()] = v
    noted, end, rest = m[2].rpartition("-->")  # 只在最后一个注释结束之前查找，避免反复搜索没有结束的注释
    body = (re.sub(r"<!--.*?-->", "", noted + end, flags=re.S) + rest).replace("\r\n", "\n").strip()
    title, name, parts = "", None, OrderedDict()
    for line, code in code_lines(body)[0]:
        if not code and not title and (t := re.match(r"# +(.+)", line)):
            title = t[1].strip()
        if not code and (s := re.match(r"## +(.*)", line)):
            name = RENAMED.get(s[1].strip().lower(), s[1].strip())
            parts[name] = []
        elif name is not None:
            parts[name].append(line)
    return head, title, OrderedDict((k, "\n".join(v).strip()) for k, v in parts.items())


def hide(text, reason, at):
    """返回隐藏后的记录：保留作者、时间和记录之间的关系，去掉标题、正文和其他文字。"""
    head, _, _ = parse(text)
    show = lambda v: f"[{', '.join(v)}]" if isinstance(v, list) else v
    keep = [f"{k}: {show(v)}".rstrip() for k, v in head.items() if k in ("by", "decided", "at", "from", "uses", "about", "result", "pr", "issue")]
    return "\n".join(["---", *keep, f"hidden: {reason}", f"hidden_at: {at}", "---", "", "# 已隐藏的记录", ""])


def hidden_file(text):
    """已隐藏的附件原处保留“文件名.hidden”，内容为原因和时间。返回原因，格式不符则为空。"""
    m = re.fullmatch(r"(.+)\r?\n\d{8}-\d{6}\r?\n", text)
    return m[1] if m and m[1] in REASONS.values() else ""


class Entry:
    def __init__(self, path, text):
        m = ENTRY_PATH.fullmatch(path)
        self.path, self.problem, self.id = path, m[1], m[2]
        self.head, self.title, self.parts = parse(text)
        s = STAMPED.fullmatch(self.id)
        self.login = s[2] if s else ""  # 编号中包含的账号；自定义编号没有
        self.at = s[1] if s else self.get("at")
        self.other = {}  # 语言 -> (标题, 小节)，来自课题的翻译文件

    def name(self):
        """当前语言的标题，没有翻译时使用原标题。"""
        if self.hidden:
            return tr("已隐藏的记录", "Hidden record")
        return self.other.get(_lang, ("",))[0] or self.get(f"title_{_lang}") or self.title

    def sections(self):
        """当前语言的正文，没有翻译时使用原文。"""
        return self.parts if self.hidden else self.other.get(_lang, ("", None))[1] or self.parts

    def get(self, k, default=""):
        """返回单个值，列表会转成文字。"""
        v = self.head.get(k, default)
        return ",".join(v) if isinstance(v, list) else v

    def list(self, k):
        v = self.head.get(k)
        return v if isinstance(v, list) else ([v] if v else [])

    @property
    def claim(self):
        """有依据的是研究结果，没有依据的是问题。"""
        return bool(self.parts.get("依据"))

    @property
    def hidden(self):
        """维护者隐藏的原因，没有隐藏则为空。"""
        return self.get("hidden")

    @property
    def ongoing(self):
        """可以持续推进的问题，不会自动标为已解决。已发布的问题在 community.json 中列出。"""
        return not self.claim and (self.get("ongoing") == "yes" or self.id in CONFIG.get("ongoing", []))

    @property
    def gap(self):
        return self.parts.get("待解决", "")


class World:
    """全部记录。编号在整个项目中唯一，因此可以跨课题引用。"""

    def __init__(self, files):
        self.entries, self.bad, self.twice = {}, {}, []
        for path, text in sorted(files.items()):
            if not ENTRY_PATH.fullmatch(path):
                continue
            try:
                e = Entry(path, text)
            except ValueError as err:
                self.bad[path] = str(err)
                continue
            if e.id in self.entries:
                self.twice.append(path)
                continue
            self.entries[e.id] = e
        self.kids, self.replies, self.users = {}, {}, {}
        for e in sorted(self.entries.values(), key=lambda e: (e.at, e.id)):
            self.kids.setdefault(e.get("from"), []).append(e)
            if e.get("about"):
                self.replies.setdefault(e.get("about"), []).append(e)
            for u in self.deps(e.id):
                self.users.setdefault(u, []).append(e)

    # ---- 后续研究 ----
    def chain(self, xid):
        """从课题到这条记录的路径。"""
        out = []
        while xid in self.entries and xid not in out:
            out.append(xid)
            xid = self.entries[xid].get("from")
        return out[::-1]

    def children(self, xid):
        return self.kids.get(xid, [])

    @cached_property
    def history(self):
        from history_links import Index
        return Index(self.entries)

    @cached_property
    def paper_imports(self):
        """题库按主文献识别论文，保留原编号、原上级和验证关系。"""
        out = {}
        for x in self.entries.values():
            if x.problem != "pool" or x.hidden or not x.claim or x.get("pool"):
                continue
            url = x.get("paper").rpartition(" | ")[2]
            if re.match(r"https?://(?:(?:dx\.)?doi\.org/10\.|arxiv\.org/(?:abs|pdf)/|pmc\.ncbi\.nlm\.nih\.gov/articles/PMC)", url, re.I):
                out[x.id] = x
        # Verifications filed under a pool group can have no paper field.
        # Follow the explicit target only, preserving the real parent.
        for xid in list(out):
            for reply in self.replies.get(xid, []):
                if reply.problem == "pool" and not reply.hidden and reply.claim:
                    out[reply.id] = reply
        return out

    def topic_records(self, top):
        """展示范围和研究继承关系分开。候选文献不属于研究记录。"""
        if top != "paper-check":
            return self.under(top)
        direct = (k for k in self.under(top) if not self.entries[k].hidden)
        return list(dict.fromkeys([*direct, *self.paper_imports]))

    def under(self, xid):
        """这条记录和它的全部后续记录。"""
        out, todo = [], [xid]
        while todo:
            x = todo.pop()
            if x in self.entries and x not in out:
                out.append(x)
                todo += [k.id for k in self.children(x)]
        return out

    def skipped(self, xid):
        return {s for u in self.chain(xid) for s in self.entries[u].list("skips")}

    def inherited(self, xid):
        """上级记录中已有的研究结果，不含声明排除的。"""
        chain, skip = self.chain(xid), self.skipped(xid)
        got = [self.entries[u] for u in chain[:-1] if self.entries[u].claim]
        got += [k for u in chain[:-1] for k in self.children(u) if k.claim and k.id not in chain]
        return [e for e in got if e.id not in skip]

    def rules(self, xid):
        """各级记录的研究要求。"""
        return [(u, self.entries[u].sections()["研究要求"]) for u in self.chain(xid) if self.entries[u].sections().get("研究要求")]

    def checks(self, xid):
        """各级记录指定的检查程序。"""
        return list(dict.fromkeys((self.entries[u].problem, self.entries[u].get("check")) for u in self.chain(xid) if self.entries[u].get("check")))

    # ---- 验证 ----
    def may_replace(self, xid, login):
        e = self.entries.get(xid)
        return bool(e) and login.lower() in [x.lower() for x in [e.get("by"), *e.list("handover")]]

    def latest(self, xid):
        """返回原作者更新后的最新版本。"""
        seen = set()
        while xid not in seen:
            seen.add(xid)
            new = [r for r in self.replies.get(xid, []) if r.get("result") == "replaces" and not r.hidden and self.may_replace(xid, r.get("by"))]
            if not new:
                break
            xid = new[-1].id
        return xid

    def valid_replies(self, xid):
        """有效的验证：验证本身没有被推翻。作者验证自己的结果为一致时不计入；作者更正自己的结果、解决自己提出的问题时计入。"""
        e = self.entries.get(xid)
        return [r for r in self.replies.get(xid, []) if r.get("result") in ("holds", "fails", "partly") and not r.hidden
                and (r.get("by").lower() != (e.get("by").lower() if e else "") or r.get("result") != "holds" or e and not e.claim) and not self.broken_at(r.id)]

    def broken_at(self, xid):
        """最近一次被验证为不一致的时间；已隐藏的记录为隐藏的时间。没有则为空。"""
        if xid in self.entries and self.entries[xid].hidden:
            return self.entries[xid].get("hidden_at")
        if xid not in self.entries or not self.entries[xid].claim:
            return ""
        return max([r.at for r in self.valid_replies(xid) if r.get("result") in ("fails", "partly")], default="")

    def solutions(self, xid):
        """对问题提交的解答，取最新版本。已隐藏的和验证后不成立的不计入。"""
        got = [self.latest(r.id) for r in self.replies.get(xid, []) if r.get("result") == "holds" and not r.hidden]
        return [self.entries[u] for u in dict.fromkeys(got) if not self.broken_at(u)]

    def pending(self, xid):
        """等待他人验证的解答。"""
        e = self.entries[xid]
        if e.claim or e.ongoing or self.mark(xid) == "已解决":
            return []
        return self.solutions(xid)

    def owner(self, e):
        """这条记录的进展通知到哪个征集中的问题：被解答的问题，否则是最近的上级。没有则为空。"""
        ups = [e.get("about"), *self.chain(e.id)[-2::-1]]
        return next((u for u in ups if u in self.entries and self.entries[u].get("call") == "yes"), "")

    def mark(self, xid):
        e = self.entries[xid]
        if e.hidden:
            return "已隐藏"
        got = {r.get("result") for r in self.valid_replies(xid)}
        if not e.claim:
            # 解答需经他人验证，结果一致
            if not e.ongoing and any(self.mark(s.id) == "已验证，结果一致" for s in self.solutions(xid)):
                return "已解决"
            return "研究中" if self.children(xid) or got else "待研究"
        if not got:
            return UNVERIFIED
        if got == {"holds"}:
            return "已验证，结果一致"
        return "已验证，结果不一致" if got == {"fails"} else "已验证，结论有分歧"

    # ---- 引用 ----
    def deps(self, xid):
        e = self.entries.get(xid)
        # 被验证的记录是讨论对象，不算依据
        return [u for u in e.list("uses") if u != e.get("about")] if e else []

    def shaken_at(self, xid, seen=()):
        """引用的记录被验证为不一致，且此后尚未复查时，返回发生的时间。"""
        if xid in seen:
            return ""
        # 这条记录验证的对象不影响它自己
        seen = (*seen, xid, self.entries[xid].get("about") if xid in self.entries else "")
        when = max([t for u in self.deps(xid) if u not in seen for t in (self.broken_at(u), self.shaken_at(u, seen)) if t], default="")
        looked = [r for r in self.replies.get(xid, []) if r.at > when and r.get("result") in ("holds", "fails", "partly") and not r.hidden and not self.broken_at(r.id)]
        return "" if looked else when

    def why_shaken(self, xid):
        seen = (xid, self.entries[xid].get("about"))
        return [u for u in self.deps(xid) if self.broken_at(u) or self.shaken_at(u, seen)]

    def unchecked(self, xid):
        """直接和间接引用的结果中，未经他人验证的有哪些。"""
        out, todo = [], self.deps(xid)
        while todo:
            u = todo.pop(0)
            if u in self.entries and u not in out and u != xid:
                out.append(u)
                todo += self.deps(u)
        return [u for u in out if self.entries[u].claim and self.mark(u) == UNVERIFIED]

    def leaning(self, xid):
        """直接或间接引用它的其他作者的记录数。"""
        out, todo = set(), [xid]
        while todo:
            for e in self.users.get(todo.pop(), []):
                if e.id not in out and e.id != xid:
                    out.add(e.id)
                    todo.append(e.id)
        return len([x for x in out if self.entries[x].get("by") != self.entries[xid].get("by")])

    def status(self, xid):
        if self.entries[xid].hidden:
            return "已隐藏"
        if self.latest(xid) != xid:
            return "已有更新版本"
        return self.mark(xid) + ("，依据待复查" if self.shaken_at(xid) else "")

    def result(self, e):
        """验证结论的显示文字。"""
        old = self.entries.get(e.get("about"))
        return "解决了该问题" if e.get("result") == "holds" and old and not old.hidden and not old.claim else RESULTS.get(e.get("result"), "")

    def closed(self, xid, today):
        """这条记录或上级记录已过的截止日期。"""
        return next((self.entries[u].get("until") for u in self.chain(xid) if self.entries[u].get("until") and self.entries[u].get("until") < today), "")

    def place(self, target, how):
        """确定新记录的位置：how 为 from（后续研究）或 about（验证）。返回 (from, uses)。"""
        t = self.entries[target]
        if how == "about":
            return (t.id if not t.claim or not t.get("from") else t.get("from")), []
        return t.id, ([t.id] if t.claim else [])


def archived(problem):
    """Archive IDs remain readable but are not active research topics."""
    return problem in CONFIG.get("archives", [])


def topic_order(problem):
    """课题的排序依据。community.json 的 order 排在最前，last 排在最后，其余按编号排在中间。"""
    first, last = CONFIG.get("order", []), CONFIG.get("last", [])
    if problem in first:
        return 0, first.index(problem), problem
    return (2, last.index(problem), problem) if problem in last else (1, 0, problem)


def problems(root=ROOT):
    """活跃课题，按 topic_order 排列。"""
    names = [p.parent.parent.name for p in (root / "problems").glob("*/entries/*.md") if p.stem == p.parent.parent.name and not archived(p.stem)]
    return sorted(names, key=topic_order)


def read_files(root=ROOT):
    out = {}
    for p in (root / "problems").glob("*/entries/*.md"):
        rel = p.relative_to(root).as_posix()
        if p.is_file() and ENTRY_PATH.fullmatch(rel):
            out[rel] = p.read_text(encoding="utf-8", errors="replace")
    return out


def translate(w, root=ROOT):
    """读取课题附带的翻译：translations/编号.en.md 为全文，translations/titles.en.json 为标题。"""
    for p in sorted((root / "problems").glob("*/translations/*")):
        m = re.fullmatch(rf"([a-z0-9-]+)\.({'|'.join(LANGS)})\.(md|json)", p.name)
        if m and m[3] == "json":
            for xid, title in json.loads(p.read_text(encoding="utf-8")).items():
                if xid in w.entries:
                    w.entries[xid].other.setdefault(m[2], (title, None))
        elif m and m[1] in w.entries:
            _, title, parts = parse("---\nlang: " + m[2] + "\n---\n" + p.read_text(encoding="utf-8"))
            w.entries[m[1]].other[m[2]] = (title, parts)
    return w


def attached(x, root=ROOT):
    """一条记录的附件：[(目录内的路径, 字节数)]。"""
    d = root / "problems" / x.problem / "files" / x.id
    return sorted((p.relative_to(d).as_posix(), p.stat().st_size) for p in d.rglob("*") if p.is_file())


def size_text(n):
    return tr(f"{n} 字节", f"{n} bytes") if n < 1000 else f"{n / 1000:.0f} KB" if n < 1_000_000 else f"{n / 1_000_000:.1f} MB"


def world(root=ROOT):
    return translate(World(read_files(root)), root)
