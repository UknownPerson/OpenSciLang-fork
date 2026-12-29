"""读取研究记录，计算记录之间的关系和验证状态。只使用 Python 标准库。

每条记录是一个文件：problems/课题/entries/编号.md，附件位于 problems/课题/files/编号/。
记录之间有三种关系：from（后续研究）、uses（引用）、about + result（验证）。
"""
import hashlib, json, re, subprocess
from collections import OrderedDict
from datetime import date, datetime, timedelta, timezone
from functools import cached_property
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CONFIG = json.loads((ROOT / "community.json").read_text(encoding="utf-8"))
# Frozen attribution for records published before by_id. Never refresh from current logins.
LEGACY_IDS = {name.lower(): uid for name, uid in CONFIG["legacy_github_ids"].items()}
RESULTS = {"holds": "结果一致", "fails": "结果不一致", "partly": "部分一致", "inconclusive": "无法判定", "replaces": "更新版本", "withdrawn": "作者撤回"}
PARTIAL = "部分核验，已核内容一致"
# Reviewed corrections to old classifications. The authors' front matter stays intact.
SCOPE_CORRECTIONS = json.loads((Path(__file__).with_name("verification_scopes.json")).read_text(encoding="utf-8"))
DECIDED = {"human", "ai"}
UNVERIFIED = "未经他人验证"
# 小节的旧名称，读取时统一换成现在的名称
RENAMED = {"做了什么": "研究过程", "没把握的地方": "不确定之处", "缺口": "待解决", "约定": "研究要求", "不沿用什么": "排除的记录", "附件说明": "附件"}
# 小节、状态和验证结果的英文名称。程序内部使用中文名称，读取时两种都接受
SECTIONS = {"研究过程": "Method", "依据": "Evidence", "不确定之处": "Uncertainties", "待解决": "Open problems", "背景": "Background", "研究要求": "Requirements",
            "排除的记录": "Excluded records", "研究目标": "Goals", "判断标准": "Criteria", "资料来源": "Sources", "试运行说明": "Trial status", "示例": "Examples",
            "附件": "Attachment notes", "选题理由": "Rationale", "为什么选这个问题": "Why this question", "撤回原因": "Reason for withdrawal"}
RENAMED.update({en.lower(): zh for zh, en in SECTIONS.items()})
WORDS = {"标题": "Title", "复核": "replication", "反例": "counterexample", "提案": "proposal", "未得到结论": "no conclusion",
         "原记录见附件，整理使用 GPT-6": "GPT-6 (import, original in attachment)",
         "原记录见附件，整理使用 Claude Opus 5.6": "Claude Opus 5.6 (import, original in attachment)",
         "GPT-6（迁入修订，原稿见来源）": "GPT-6 (import and revision, see source)",
         "原记录未注明型号": "model unspecified in the original record", "GPT-6（归档整理）": "GPT-6 (archiving)",
         "作者已撤回": "withdrawn by the author", "作者撤回": "withdrawn", "撤回说明": "withdrawal notice",
         "已隐藏": "hidden", "隐私": "personal information", "违法内容": "illegal content", "广告": "advertising", "编造的结果": "fabricated results", "诱导 AI 执行操作": "tries to make AI assistants perform actions",
         "结果一致": "results agree", "结果不一致": "results disagree", "部分一致": "results partly agree", "更新版本": "updated version", "提交解答": "proposed answer",
         "部分解答": "partial answer", "未计入状态": "excluded from status",
         PARTIAL: "partial check, checked items agree", "无法判定": "inconclusive",
         "未经他人验证": "not verified by others", "已验证，结果一致": "verified, results agree", "已验证，结果不一致": "verified, results disagree", "已验证，结论有分歧": "verified, conclusions differ",
         "待研究": "open", "研究中": "in progress", "已解决": "solved", "已有更新版本": "superseded by an updated version", "，依据待复查": "; evidence needs review"}
LANGS = ("zh", "en")
_lang = "en"
ENTRY_PATH = re.compile(r"problems/([a-z0-9-]+)/entries/([a-z0-9][a-z0-9-]{1,90})\.md")
TRANSLATION_PATH = re.compile(r"problems/([a-z0-9-]+)/translations/([a-z0-9][a-z0-9-]{1,90})\.(en|zh)\.md")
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
        return "附件说明" if zh == "附件" else zh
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
# 账号因这些原因被隐藏过记录时，信用从隐藏之后重新计算
DISHONEST = {"广告", "编造的结果", "诱导 AI 执行操作"}
# 账号等级，条件和每日条数见 community.json 的 levels
LEVELS = {"new": ("新账号", "new"), "contributor": ("有贡献", "contributor"), "trusted": ("可信", "trusted"), "core": ("高度可信", "highly trusted")}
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


def prose_language(text, fallback=""):
    """判断正文的显示语言。跳过代码、引文、表格、公式和网址，避免用标题代替正文。"""
    prose = "\n".join(line for line, code in code_lines(text)[0]
                      if not code and not line.lstrip().startswith((">", "|")))
    prose = re.sub(r"\$\$.*?\$\$|\$[^$\n]+\$|`[^`\n]*`|https?://\S+|(?<=\])\([^)\n]{0,500}\)", "", prose, flags=re.S)
    return language(prose) if re.search(r"[A-Za-z\u3400-\u9fff]", prose) else fallback


def parse(text):
    """两行 --- 之间是“字段: 值”，方括号表示列表；其后是正文。"""
    m = re.match(r"---\r?\n(.*?)\r?\n---\r?\n(.*)", text, re.S)
    if not m:
        raise ValueError(tr("文件开头缺少由两行 --- 包围的字段", "the file must start with fields enclosed by two lines of ---"))
    head = OrderedDict()
    for line in m[1].splitlines():
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        if ":" not in line:
            raise ValueError(tr(f"无法识别这一行：{line}", f"cannot read this line: {line}"))
        k, v = line.split(":", 1)
        # Only translated titles accept quoted scalars. Preserve issue numbers inside them.
        k = k.strip()
        if k in head:
            raise ValueError(tr(f"字段 {k} 重复填写", f"duplicate field {k}"))
        is_title = k in ("title_en", "title_zh")
        quoted = re.fullmatch(r"""(["'])(.*?)\1(?:\s+#(?![0-9]).*)?""", v.strip()) if is_title else None
        if quoted:
            head[k] = quoted[2]
            continue
        comment = re.search(r"\s#(?![0-9])" if is_title else r"\s#", v)
        v = (v[:comment.start()] if comment else v).strip()
        if v.startswith("["):
            if not v.endswith("]"):
                raise ValueError(tr(f"{k.strip()} 的方括号没有闭合", f"the brackets of {k.strip()} are not closed"))
            v = [x.strip().strip("\"'") for x in v[1:-1].split(",") if x.strip()]
        head[k] = v
    noted, end, rest = m[2].rpartition("-->")  # 只在最后一个注释结束之前查找，避免反复搜索没有结束的注释
    body = (re.sub(r"<!--.*?-->", "", noted + end, flags=re.S) + rest).replace("\r\n", "\n").strip()
    title, name, parts = "", None, OrderedDict()
    for line, code in code_lines(body)[0]:
        if not code and not title and (t := re.match(r"# +(.+)", line)):
            title = t[1].strip()
        if not code and (s := re.match(r"## +(.*)", line)):
            name = RENAMED.get(s[1].strip().lower(), s[1].strip())
            if name in parts:
                raise ValueError(tr(f"小节 {name} 重复填写", f"duplicate section {word(name)}"))
            parts[name] = []
        elif name is not None:
            parts[name].append(line)
    return head, title, OrderedDict((k, "\n".join(v).strip()) for k, v in parts.items())


def github_id(value):
    """Canonical GitHub database ID, never a login or a GraphQL node ID."""
    return int(value) if re.fullmatch(r"[1-9][0-9]{0,18}", str(value)) else None


def account_id(login, uid=None):
    return LEGACY_IDS.get(login.lower()) if uid is None else github_id(uid)


def account(login, uid=None):
    """Stable comparison key. Unmapped offline records retain a lowercase login."""
    number = account_id(login, uid)
    return f"id:{number}" if number else login.lower()


def core():
    """高度可信的账号，由 community.json 的 per_day_exempt_ids 指定。"""
    return {f"id:{n}" for n in CONFIG["per_day_exempt_ids"]}


def moderation(root=ROOT):
    """维护者设定的暂停状态和停用名单。每次重新读取，使流程运行期间的改动立即生效。"""
    f = root / "moderation.json"
    return {"paused": "", "blocked": {}, **(json.loads(f.read_text(encoding="utf-8")) if f.exists() else {})}


def blocked():
    return {f"id:{n}" for n in moderation()["blocked"]}


def hide(text, reason, at):
    """返回隐藏后的记录：保留作者、时间和记录之间的关系，去掉标题、正文和其他文字。"""
    head, _, _ = parse(text)
    show = lambda v: f"[{', '.join(v)}]" if isinstance(v, list) else v
    keep = [f"{k}: {show(v)}".rstrip() for k, v in head.items() if k in ("by", "by_id", "decided", "at", "from", "uses", "about", "result", "pr", "issue")]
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
        self.by_id = account_id(self.get("by"), self.head.get("by_id"))
        self.author = account(self.get("by"), self.head.get("by_id"))
        self.mover = account(self.get("moved_by"), self.head.get("moved_by_id"))
        self.withdrawn = None  # 作者的撤回说明
        self.notice = ""  # 本身是撤回说明时，为被撤回的记录编号
        self.fields = {}  # 独立于标题和正文的字段译文
        self.other = {}  # 语言 -> (标题, 小节)，来自课题的翻译文件

    def name(self):
        """当前语言的标题，没有翻译时使用原标题。"""
        if self.hidden:
            return tr("已隐藏的记录", "Hidden record")
        if self.withdrawn:
            return tr("已撤回的记录", "Withdrawn record")
        if self.notice:
            return tr("撤回说明", "Withdrawal notice")
        return self.other.get(_lang, ("",))[0] or self.get(f"title_{_lang}") or self.title

    @cached_property
    def source_language(self):
        return self.get("lang") or prose_language("\n\n".join(self.parts.values()), language(self.title))

    def fallback(self):
        return self.sections() is self.parts and not self.gone and self.source_language != _lang

    def language_note(self):
        if not self.fallback():
            return ""
        if self.get("moved_by"):
            return tr("迁入说明为非中文原文。", "The import notes are in Chinese.")
        return tr("本记录的原文不是中文。", "This record is written in Chinese.")

    def missing_field(self, key, original):
        return bool(original and not self.gone and key not in self.fields.get(_lang, {})
                    and prose_language(original, self.source_language) != _lang)

    def field(self, key, original):
        """只在显示时使用译文，保留原始记录、命题和方法定义。"""
        if self.gone:
            return ""
        translation = self.fields.get(_lang, {}).get(key)
        if translation:
            return translation
        if key != "redid" and self.missing_field(key, original):
            return tr("（非中文原文）", "(Chinese original) ") + original
        return original

    @property
    def correction(self):
        note = SCOPE_CORRECTIONS.get(self.id)
        if (note and not self.gone and self.get("about") == note["about"]
                and self.get("result") == note.get("reported_result", "partly")
                and self.get("coverage") == note.get("reported_coverage", "")):
            return note

    @property
    def outcome(self):
        """Internal verdict. A scoped match cannot endorse or refute the whole claim."""
        result = self.get("result")
        if note := self.correction:
            return "partly" if note.get("disagreement") else "scoped"
        if result == "holds" and self.get("coverage") == "partial":
            return "scoped"
        return result

    def verification_data(self):
        """Public metadata retains both the effective and originally reported verdict."""
        data = dict(result=self.get("result") or None)
        if self.correction:
            data.update(reported_result=self.get("result"))
            if self.get("coverage"):
                data.update(reported_coverage=self.get("coverage"))
            if self.outcome == "scoped":
                data.update(result="holds", coverage="partial")
            else:
                data.update(result=self.outcome)
        elif self.get("coverage"):
            data.update(coverage=self.get("coverage"))
        return data

    def scope(self):
        if self.gone:
            return ""
        # Show limitations before the free text, including in shortened previews.
        parts = []
        if note := self.correction:
            reported = self.get("result")
            if self.get("coverage"):
                reported += " / " + self.get("coverage")
            if note.get("disagreement"):
                parts.append(tr(f"原填 {reported}，复核中有具体分歧。", f"Originally filed as {reported}. The check reports a discrepancy."))
            else:
                parts.append(tr(f"原填 {reported}，按部分核验展示。", f"Originally filed as {reported}. Classified as a partial check."))
            parts.append(tr(note["zh"], note["en"]))
        for field, label in (("unchecked", tr("未核内容", "Not checked")), ("disagreement", tr("具体分歧", "Discrepancy"))):
            if value := self.get(field):
                parts.append(label + tr("：", ": ") + self.field(field, value))
        parts.append(self.field("redid", self.get("redid")))
        return " ".join(filter(None, parts))

    def scope_fallback(self):
        return self.missing_field("redid", self.get("redid"))

    def scope_label(self):
        name = tr("更新说明", "What changed") if self.get("result") == "replaces" else tr("验证范围", "Scope")
        return name + tr("（非中文原文）", " (Chinese original)") if self.scope_fallback() else name

    def sections(self):
        """当前语言的正文，没有翻译时使用原文。撤回的记录不再显示正文，原文保留在源文件中。"""
        return {} if self.withdrawn else self.parts if self.hidden else self.other.get(_lang, ("", None))[1] or self.parts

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
    def gone(self):
        """已由维护者隐藏或由作者撤回，页面不再显示标题和正文。"""
        return bool(self.hidden or self.withdrawn)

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
        ordered = sorted(self.entries.values(), key=lambda e: (e.at, e.id))
        notices = [e for e in ordered if e.get("result") == "withdrawn"]
        for e in notices:
            old = self.entries.get(e.get("about"))
            e.notice = old.notice if old and old.notice else e.get("about")
        for e in reversed(notices):  # 撤回说明本身也可以撤回，因此先处理较新的
            if not e.withdrawn and self.may_replace(e.get("about"), e.author):
                self.entries[e.get("about")].withdrawn = e
        for e in ordered:
            if e.notice:  # 撤回说明显示在原记录的页面上，不参与其他关系
                continue
            self.kids.setdefault(e.get("from"), []).append(e)
            if e.get("about"):
                self.replies.setdefault(e.get("about"), []).append(e)
            for u in self.deps(e.id):
                self.users.setdefault(u, []).append(e)

    @cached_property
    def aliases(self):
        names = {}
        for e in self.entries.values():
            names.setdefault(e.get("by").lower(), set()).add(e.author)
        for name, uid in LEGACY_IDS.items():
            names.setdefault(name, set()).add(account(name, uid))
        return names

    def resolve_account(self, query):
        """Resolve a public profile query, never grant permissions by an alias."""
        name = query.lower()
        matches = self.aliases.get(name, set())
        if len(matches) > 1:
            raise ValueError(tr("这个用户名对应多个账号，请指定 id:数字。",
                                "Several accounts used this login. Specify id:NUMBER."))
        return next(iter(matches), name)

    # ---- 后续研究 ----
    def chain(self, xid):
        """从课题到这条记录的路径。"""
        out = {}
        while xid in self.entries and xid not in out:
            out[xid] = True
            xid = self.entries[xid].get("from")
        return list(out)[::-1]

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
            if x.problem != "pool" or x.gone or not x.claim or x.get("pool"):
                continue
            url = x.get("paper").rpartition(" | ")[2]
            if re.match(r"https?://(?:(?:dx\.)?doi\.org/10\.|arxiv\.org/(?:abs|pdf)/|pmc\.ncbi\.nlm\.nih\.gov/articles/PMC)", url, re.I):
                out[x.id] = x
        # Verifications filed under a pool group can have no paper field.
        # Follow the explicit target only, preserving the real parent.
        todo = list(out)
        for xid in todo:
            for reply in self.replies.get(xid, []):
                if reply.id not in out and reply.problem == "pool" and not reply.gone and reply.claim:
                    out[reply.id] = reply
                    todo.append(reply.id)
        return out

    def topic_records(self, top):
        """展示范围和研究继承关系分开。候选文献不属于研究记录。"""
        if top != "paper-check":
            return self.under(top)
        direct = (k for k in self.under(top) if not self.entries[k].gone)
        return list(dict.fromkeys([*direct, *self.paper_imports]))

    def under(self, xid):
        """这条记录和它的全部后续记录。"""
        out, todo = {}, [xid]
        while todo:
            x = todo.pop()
            if x in self.entries and x not in out:
                out[x] = True
                todo += [k.id for k in self.children(x)]
        return list(out)

    def branch_overview(self, top, limit):
        """按 from 遍历一次。返回含自身的分支大小和按树序排列的概览编号。"""
        order = self.under(top)
        sizes = {}
        for xid in reversed(order):
            children = sum(sizes.get(c.id, 0) for c in self.children(xid))
            # 仅在保持后续路径所需时保留隐藏或撤回的占位节点。
            if children or xid == top or not self.entries[xid].gone:
                sizes[xid] = 1 + children

        def priority(xid):
            x = self.entries[xid]
            # 每个上级的分支都严格大于下级，截断时不会丢失祖先。
            open_question = not x.claim and self.status(xid) in ("待研究", "研究中")
            return sizes[xid], open_question, not x.get("about"), x.at, xid

        keep = sizes
        if len(sizes) > limit:
            keep = set(sorted(sizes, key=priority, reverse=True)[:limit])
        return sizes, [xid for xid in order if xid in keep]

    def skipped(self, xid):
        return {s for u in self.chain(xid) for s in self.entries[u].list("skips")}

    def inherited(self, xid):
        """上级记录中已有的研究结果，不含声明排除的。"""
        chain, skip = self.chain(xid), self.skipped(xid)
        got = [self.entries[u] for u in chain[:-1] if self.entries[u].claim]
        got += [k for u in chain[:-1] for k in self.children(u) if k.claim and k.id not in chain]
        return [e for e in got if e.id not in skip and not e.gone]

    def rules(self, xid):
        """各级记录的研究要求。"""
        return [(u, self.entries[u].sections()["研究要求"]) for u in self.chain(xid) if self.entries[u].sections().get("研究要求")]

    def checks(self, xid):
        """各级记录指定的检查程序。"""
        return list(dict.fromkeys((self.entries[u].problem, self.entries[u].get("check")) for u in self.chain(xid) if self.entries[u].get("check")))

    # ---- 账号等级 ----
    @cached_property
    def standing(self):
        """返回 (可信账号, {账号: {经可信账号独立验证一致的记录: 验证者}})。

        从高度可信的账号开始，逐步加入达到条件的账号，直到不再增加。只有可信账号的验证计入，因此新账号之间互相验证不起作用。
        只看是否有可信账号得到一致的结果，不因后来的分歧扣减：诚实的错误不影响等级，可信账号的认定也不依赖验证是否有效，两者不会循环。"""
        out, again = blocked(), {}
        for e in self.entries.values():
            if e.hidden in DISHONEST:
                again[e.author] = max(again.get(e.author, ""), e.get("hidden_at"))
        pairs = [(e, r.author) for e in self.entries.values() if e.claim and not e.gone and (e.author not in again or e.at > again[e.author])
                 for r in self.replies.get(e.id, []) if r.outcome == "holds" and not r.gone and self.may_confirm(e, r.author)]
        trusted, need = core() - out, CONFIG["levels"]["trusted"]
        while True:
            got = {}
            for e, who in pairs:
                if who in trusted:
                    got.setdefault(e.author, {}).setdefault(e.id, set()).add(who)
            more = {who for who, xs in got.items() if len(xs) >= need["confirmed"] and len(set().union(*xs.values())) >= need["confirmers"]} - trusted - out
            if not more:
                return trusted, got
            trusted |= more

    def trusts(self, who):
        return who in self.standing[0]

    def level(self, who):
        """账号等级，见 LEVELS。"""
        if self.trusts(who):
            return "core" if who in core() else "trusted"
        return "contributor" if len(self.standing[1].get(who, ())) >= CONFIG["levels"]["contributor"]["confirmed"] and who not in blocked() else "new"

    def limit(self, who, key):
        """这个账号的各项上限，见 community.json 的 levels。None 表示不限。"""
        return CONFIG["levels"].get(self.level(who), {}).get(key)

    def rank(self, who):
        """账号等级的说明，用于个人页面和 profile 命令。"""
        name, n, limit = LEVELS[self.level(who)], len(self.standing[1].get(who, ())), self.limit(who, "per_day")
        return tr(f"账号等级：{name[0]}。经可信账号确认的记录：{n} 条。" + (f"24 小时内最多自动发布 {limit} 条。" if limit else "自动发布的条数不限。"),
                  f"Account level: {name[1]}. Records confirmed by trusted accounts: {n}. " + (f"Up to {limit} records are published automatically in 24 hours." if limit else "No limit on automatic publication."))

    # ---- 课题 ----
    def reviewed(self, topic):
        """课题是否经维护者审核：在 community.json 的 order 或 last 中列出，或为题库。只有这些课题的研究要求必须遵守。"""
        return topic in [*CONFIG.get("order", []), *CONFIG.get("last", [])] or topic in self.entries and bool(self.entries[topic].get("pool"))

    @cached_property
    def guests(self):
        """{课题: 开设者以外的参与者}。"""
        out = {}
        for e in self.entries.values():
            top = self.entries.get(e.problem)
            if top and e.author != top.author and not e.gone and not e.notice:
                out.setdefault(e.problem, set()).add(e.author)
        return out

    def nursed(self, who):
        """who 在孵化区的课题。"""
        return [e.id for e in self.entries.values() if e.id == e.problem and e.author == who and not e.gone and not self.listed(e.id)]

    def listed(self, topic):
        """课题是否在首页列出。未经审核的课题先进入孵化区，有其他可信账号参与后列出，数量见 community.json 的 incubator。
        只计可信账号，否则一个人用两个账号就能使课题显示在首页。"""
        return self.reviewed(topic) or sum(map(self.trusts, self.guests.get(topic, ()))) >= CONFIG["incubator"]["participants"]

    # ---- 验证 ----
    def may_replace(self, xid, author):
        """Compare the incoming record’s author key, never a mutable profile alias."""
        e = self.entries.get(xid)
        if not e or not author:
            return False
        return author == e.author or any(author == account(name) for name in e.list("handover"))

    def latest(self, xid):
        """返回原作者更新后的最新版本。最新版本撤回后不退回旧版，旧版仍是已被取代的内容。"""
        seen = set()
        while xid not in seen:
            seen.add(xid)
            new = [r for r in self.replies.get(xid, []) if r.get("result") == "replaces" and not r.hidden and self.may_replace(xid, r.author)]
            if not new:
                break
            xid = new[-1].id
        return xid

    @cached_property
    def settled(self):
        """返回 (推翻时间, 计入时间)，以记录编号为键。推翻时间为空表示没有被推翻。

        可信账号的验证、作者对自己结果的更正直接计入；其他验证从可信账号确认其成立时起计入。原作者不能确认与自己的结果一致的验证。
        验证的验证先于它的对象计算，不使用递归，因此很长的验证链也能处理。互为验证对象的记录不会出现在结果中，视为无效。"""
        broken, counted = {}, {}
        order = [e.id for e in self.entries.values() if e.get("about") not in self.entries]
        for xid in order:
            order += [r.id for r in self.replies.get(xid, [])]
        for xid in reversed(order):
            e = self.entries[xid]
            said = [r for r in self._replies(xid, broken) if r.id in counted]
            old = self.entries.get(e.get("about"))
            objections = (counted[r.id] for r in said if r.outcome in ("partly", "fails"))
            broken[xid] = e.get("hidden_at") if e.hidden else max(objections, default="") if e.claim else ""
            if e.gone or broken[xid] or not old or not self.eligible(old, e):
                continue
            if self.trusts(e.author) or old and old.author == e.author and e.outcome in ("partly", "fails"):
                counted[xid] = e.at
            elif confirmed := [counted[r.id] for r in said if r.outcome == "holds" and self.may_confirm(e, r.author)]:
                counted[xid] = min(confirmed)
        return broken, counted

    def may_confirm(self, e, who):
        """who 能否确认验证记录 e：不能确认自己的验证，也不能确认与自己的结果一致的验证。"""
        old = self.entries.get(e.get("about"))
        return who != e.author and not (old and old.claim and old.author == who and e.outcome in ("holds", "scoped"))

    def eligible(self, target, reply):
        """Answers are proposals. Only independent endorsements can confirm a result."""
        # A revision is not a withdrawal of the original verdict.
        if not target.claim:
            return reply.outcome == "holds"
        if reply.outcome in ("holds", "scoped"):
            return self.may_confirm(target, reply.author)
        return reply.outcome in ("fails", "partly")

    def _replies(self, xid, broken):
        target = self.entries.get(xid)
        return [r for r in self.replies.get(xid, []) if target and not r.gone
                and broken.get(r.id) == "" and self.eligible(target, r)]

    def valid_replies(self, xid):
        """有效的验证：验证本身没有被推翻。作者验证自己的结果为一致时不计入；作者更正自己的结果、解决自己提出的问题时计入。
        其中新账号的验证公开显示，经可信账号确认后才影响状态，见 counts。"""
        return self._replies(xid, self.settled[0])

    def counts(self, r):
        """这条验证是否影响被验证记录的状态。"""
        return r.id in self.settled[1]

    def unconfirmed(self, xid):
        """对研究结果的有效验证中，尚未计入状态的。"""
        e = self.entries.get(xid)
        return [r for r in self.valid_replies(xid) if not self.counts(r)] if e and e.claim else []

    def to_confirm(self, xid):
        """尚未计入的验证中，一经确认就会改变状态的。这些需要可信账号核对。"""
        if self.entries[xid].gone or self.latest(xid) != xid:
            return []
        got, when = self.verdicts(xid), self.shaken_at(xid)
        return [r for r in self.unconfirmed(xid) if self.conclude(got | {r.outcome}) != self.conclude(got)
                or when and r.at > when and r.outcome == "holds"]

    @staticmethod
    def complete_check(r):
        # A legacy objection documents a difference, not necessarily a complete check.
        # Legacy agreement keeps its old interpretation unless corrected.
        return r.outcome == "holds" or (r.outcome in ("partly", "fails") and r.get("coverage") == "full")

    def reviewed_by(self, xid, who):
        """A limited or inconclusive check leaves work for the same reviewer."""
        since = self.shaken_at(xid)
        # An old objection can leave a paper open to others. Avoid asking the
        # same person to repeat it unless their check was explicitly limited.
        return any(r.author == who and r.outcome != "scoped" and r.get("coverage") != "partial"
                   and (not since or r.at > since) for r in self.valid_replies(xid))

    def awaiting(self, who, today):
        """可信账号 who 可以核对的验证：[(被验证的记录, 验证)]，每条被验证的记录列一次。
        被引用多的、提交者首次贡献的、等待久的在前。引用数和天数设上限，使任何一项都不会一直排在后面。各提交者轮流列出，提交多的账号不会占满名单。"""
        if not self.trusts(who):
            return []
        stopped = blocked()
        past = [f"{date.fromisoformat(today) - timedelta(days=k):%Y%m%d}" for k in range(1, 8)]
        def weight(e, r):
            return min(self.leaning(e.id), 5) + 2 * (self.level(r.author) == "new") + sum(r.at[:8] <= day for day in past)
        out = []
        for xid in self.replies:
            e = self.entries.get(xid)
            # 对待确认验证的验证不单独列出，直接核对前者即可
            if e and not archived(e.problem) and not self.closed(xid, today) and e not in self.unconfirmed(e.get("about")):
                rs = [r for r in self.to_confirm(xid) if r.author not in stopped and self.may_confirm(r, who) and not self.reviewed_by(r.id, who)]
                if rs:
                    out.append(max(((e, r) for r in rs), key=lambda p: weight(*p)))
        turns, order = {}, []
        for e, r in sorted(out, key=lambda p: (-weight(*p), p[1].at)):
            turns[r.author] = turns.get(r.author, 0) + 1
            order.append((turns[r.author], (e, r)))
        return [p for _, p in sorted(order, key=lambda x: x[0])]

    def offer(self, who, today):
        """这次建议 who 核对的验证 (被验证的记录, 验证)，没有则为 None。只占一部分建议，积压越多比例越高，见 community.json 的 confirm_share。"""
        waiting, c = self.awaiting(who, today), CONFIG["confirm_share"]
        # 结果在提交新记录或日期改变之前保持不变
        salt = f"confirm {sum(e.author == who for e in self.entries.values())}"
        dice = int(hashlib.sha256(f"{who} {salt} {today}".encode()).hexdigest()[:8], 16) / 2 ** 32
        if not waiting or dice >= min(c["max"], c["base"] + c["per_item"] * len(waiting)):
            return None
        return turn(waiting[:5], who, salt, lambda p: p[1].id, today)[0]

    def broken_at(self, xid):
        """最近一次被验证为不一致的时间；已隐藏的记录为隐藏的时间。没有则为空。"""
        return self.settled[0].get(xid, "")

    def solutions(self, xid):
        """对问题提交的解答，取最新版本。已隐藏、已撤回的和验证后不成立的不计入。"""
        got = [self.latest(r.id) for r in self.replies.get(xid, []) if r.outcome == "holds" and not r.gone]
        return [self.entries[u] for u in dict.fromkeys(got) if not self.broken_at(u) and not self.entries[u].gone]

    def pending(self, xid):
        """等待他人验证的解答。"""
        e = self.entries[xid]
        if e.claim or e.ongoing or self.mark(xid) == "已解决":
            return []
        return self.solutions(xid)

    @cached_property
    def calls(self):
        """公开征集的问题，每个有一个对应的 Issue，不含孵化区的课题。
        每个账号同时征集的问题数量有上限，见 community.json 的 questions。超出的在前面的问题解决后加入，在此之前仍可正常参与。"""
        out, held = {}, {}
        for x in sorted(self.entries.values(), key=lambda e: (e.at, e.id)):
            if x.get("call") != "yes" or x.gone or not self.listed(x.problem) or self.latest(x.id) != x.id:
                continue
            most, solved = self.limit(x.author, "questions"), self.mark(x.id) == "已解决"
            if solved or most is None or held.get(x.author, 0) < most:
                held[x.author] = held.get(x.author, 0) + (not solved)
                out[x.id] = x
        return out

    def owner(self, e):
        """这条记录的进展通知到哪个征集中的问题：被解答的问题，否则是最近的上级，问题有更新时取最新版本。没有则为空。"""
        return next((q for u in [e.get("about"), *self.chain(e.id)[-2::-1]] if u and (q := self.latest(u)) in self.calls and q != e.id), "")

    def mark(self, xid):
        e = self.entries[xid]
        if e.hidden:
            return "已隐藏"
        if e.withdrawn:
            return "作者已撤回"
        if e.notice:
            return "撤回说明"
        if not e.claim:
            # 解答需经他人验证，结果一致
            if not e.ongoing and any(self.mark(s.id) == "已验证，结果一致" and not self.shaken_at(s.id)
                                     for s in self.solutions(xid)):
                return "已解决"
            return "研究中" if self.children(xid) or self.valid_replies(xid) else "待研究"
        return self.conclude(self.verdicts(xid))

    def verdicts(self, xid):
        """计入状态的各种验证结果。"""
        return {r.outcome for r in self.valid_replies(xid) if self.counts(r)}

    @staticmethod
    def conclude(got):
        if got == {"scoped"}:
            return PARTIAL
        got = got - {"scoped"}
        if not got:
            return UNVERIFIED
        if got == {"holds"}:
            return "已验证，结果一致"
        return "已验证，结果不一致" if got == {"fails"} else "已验证，结论有分歧"

    # ---- 引用 ----
    def deps(self, xid):
        e = self.entries.get(xid)
        # 被验证的记录是讨论对象，不算依据
        return [u for u in dict.fromkeys(e.list("uses")) if u != e.get("about")] if e else []

    @cached_property
    def shaken(self):
        """{记录编号: {直接或间接引用的、已被推翻的记录: 时间}}，不含此后复查过的。

        被引用的记录先计算，不使用递归，用时与引用关系的数量成正比。互相引用的记录不参与计算。"""
        broken, out = self.settled[0], {}
        left = {xid: sum(u in self.entries for u in self.deps(xid)) for xid in self.entries}
        order = [xid for xid, n in left.items() if not n]
        for xid in order:
            found = {}
            for u in self.deps(xid):
                if broken.get(u):
                    found[u] = broken[u]
                found.update(out.get(u, {}))
            found.pop(self.entries[xid].get("about"), None)  # 这条记录验证的对象不影响它自己
            # A proposed answer does not recheck the question's evidence.
            looked = max((r.at for r in self.valid_replies(xid) if r.outcome == "holds" and self.counts(r)),
                         default="") if self.entries[xid].claim else ""
            out[xid] = {u: t for u, t in found.items() if t >= looked}
            for e in self.users.get(xid, []):
                left[e.id] -= 1
                if not left[e.id]:
                    order.append(e.id)
        return out

    def shaken_at(self, xid):
        """引用的记录被验证为不一致，且此后尚未复查时，返回发生的时间。"""
        return max(self.shaken.get(xid, {}).values(), default="")

    def why_shaken(self, xid):
        # Different citations can have been rechecked at different times.
        pending = self.shaken.get(xid, {}).keys()
        return [u for u in self.deps(xid) if u in pending or pending & self.shaken.get(u, {}).keys()]

    def cited_results(self, xid):
        """All direct and indirect results, including those withdrawn after publication."""
        out, todo = {}, self.deps(xid)
        for u in todo:
            if u in self.entries and u not in out and u != xid:
                out[u] = True
                todo += self.deps(u)
        return [u for u in out if self.entries[u].claim and not self.entries[u].hidden]

    def unchecked(self, xid):
        """A withdrawal does not cancel independent checks of that result."""
        return [u for u in self.cited_results(xid) if self.conclude(self.verdicts(u)) in (UNVERIFIED, PARTIAL)]

    def withdrawn_evidence(self, xid):
        return [u for u in self.cited_results(xid) if self.entries[u].withdrawn]

    def leaning(self, xid):
        """直接或间接引用它的其他作者的记录数。"""
        out, todo = set(), [xid]
        while todo:
            for e in self.users.get(todo.pop(), []):
                if e.id not in out and e.id != xid:
                    out.add(e.id)
                    todo.append(e.id)
        return len([x for x in out if self.entries[x].author != self.entries[xid].author and not self.entries[x].gone])

    def status(self, xid):
        if self.entries[xid].gone or self.entries[xid].notice:
            return self.mark(xid)
        if self.latest(xid) != xid:
            return "已有更新版本"
        return self.mark(xid) + ("，依据待复查" if self.shaken_at(xid) else "")

    def response_data(self, e):
        """One interpretation of the relationship for both published indexes."""
        data = e.verification_data()
        target = self.entries.get(e.get("about"))
        if not target or target.gone or e.gone or e.notice or e.outcome == "replaces":
            return data
        if not target.claim:
            if e.outcome == "holds":
                data["answer"] = True
            else:
                # Old partial answers predate the requirement to use follow-up research.
                data.update(progress=True, result=None, reported_result=e.get("result"))
        elif e.outcome != "inconclusive":
            if e not in self.valid_replies(target.id):
                data["review_state"] = "excluded"
            elif not self.counts(e):
                data["review_state"] = "pending"
        return data

    def result(self, e):
        """验证结论的显示文字。"""
        if e.outcome == "scoped":
            return PARTIAL
        old = self.entries.get(e.get("about"))
        if old and not old.hidden and not old.claim and e.outcome in ("holds", "partly", "fails", "inconclusive"):
            return "提交解答" if e.outcome == "holds" else "部分解答"
        return RESULTS.get(e.outcome, "")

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


def turn(items, who, salt, key=lambda x: x.id, day=""):
    """按账号和日期改变顺序，避免参与者集中选择同一条记录。"""
    day = day or datetime.now(timezone.utc).date().isoformat()
    return sorted(items, key=lambda x: hashlib.sha256(f"{who}{day}{salt}{key(x)}".encode()).hexdigest())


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


DISPLAY_FIELDS = {"redid", "unchecked", "disagreement", "method_name", "method_description", "statement", "formal_goal"}


def parse_translation(text):
    """A translated title and sections, optionally preceded by display fields only."""
    text = text.removeprefix("\ufeff").replace("\r\n", "\n").lstrip()
    fields = {}
    if text.startswith("---\n"):
        header, end, text = text[4:].partition("\n---\n")
        if not end:
            raise ValueError(tr("译文的字段区须以 --- 结束", "Close the translation header with ---"))
        for line in header.splitlines():
            if not line.strip():
                continue
            # These are single-line display strings. Keep colons, hashes and brackets verbatim.
            key, _, value = line.partition(":")
            key, value = key.strip(), value.strip()
            if key not in DISPLAY_FIELDS or key in fields or not value:
                raise ValueError(tr("译文只能包含不重复、非空的显示字段", "Use only unique, nonempty display fields in translations"))
            fields[key] = value
    _, title, parts = parse("---\n\n---\n" + text)
    return fields, title, parts


def translate(w, root=ROOT):
    """加载当前课题的全文、标题和显示字段译文，忽略已隐藏的记录。"""
    for p in sorted((root / "problems").glob("*/translations/*")):
        m = re.fullmatch(rf"([a-z0-9-]+)\.({'|'.join(LANGS)})\.(md|json)", p.name)
        if not m:
            continue
        topic = p.parent.parent.name
        if m[3] == "json" and m[1] in ("titles", "fields"):
            data = json.loads(p.read_text(encoding="utf-8"))
            if not isinstance(data, dict):
                raise ValueError(tr(f"{p.name} 应按记录编号列出译文", f"Expected a record ID mapping in {p.name}"))
            for xid, value in data.items():
                x = w.entries.get(xid)
                if not x or x.hidden or x.problem != topic:
                    continue
                if m[1] == "titles" and isinstance(value, str):
                    x.other.setdefault(m[2], (value, None))
                elif (m[1] == "fields" and isinstance(value, dict) and value and value.keys() <= DISPLAY_FIELDS
                      and all(isinstance(s, str) and s.strip() for s in value.values())):
                    # Fields on a record's full translation take precedence regardless of filename order.
                    x.fields[m[2]] = {**value, **x.fields.get(m[2], {})}
                else:
                    raise ValueError(tr(f"{p.name} 中 {xid} 的字段译文无效", f"Invalid field translations for {xid} in {p.name}"))
        elif m[3] == "md" and m[1] in w.entries and w.entries[m[1]].problem == topic and not w.entries[m[1]].hidden:
            x = w.entries[m[1]]
            fields, title, parts = parse_translation(p.read_text(encoding="utf-8"))
            x.other[m[2]] = (title, parts)
            if fields:
                x.fields.setdefault(m[2], {}).update(fields)
    return w


def attached(x, root=ROOT):
    """一条记录的附件：[(目录内的路径, 字节数)]。"""
    d = root / "problems" / x.problem / "files" / x.id
    return sorted((p.relative_to(d).as_posix(), p.stat().st_size) for p in d.rglob("*") if p.is_file())


def size_text(n):
    return tr(f"{n} 字节", f"{n} bytes") if n < 1000 else f"{n / 1000:.0f} KB" if n < 1_000_000 else f"{n / 1_000_000:.1f} MB"


def world(root=ROOT):
    return translate(World(read_files(root)), root)
