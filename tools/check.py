"""提交前和提交后使用的检查程序。提交的内容只作为文字读取，不会运行。"""
import importlib.util, re, subprocess, unicodedata
from datetime import datetime, timedelta, timezone
from pathlib import PurePosixPath
from lib import CONFIG, ROOT, RESULTS, DECIDED, ENTRY_PATH, FILE_PATH, STAMPED, World, read_files, REASONS, hidden_file, hide, parse

MAX_FILES, MAX_BYTES = 40, 100_000
MAX_ATTACHED, ATTACHED_BYTES = 1000, CONFIG["files_mb"] * 1_000_000  # 每次提交的附件数量和总大小
GENERATED = re.compile(r"state\.json|people/.+|problems/[a-z0-9-]+/README\.md|problems/[a-z0-9-]+/pages/.+")
FIELDS = {"by", "ai", "decided", "at", "from", "uses", "skips", "about", "result", "redid", "call", "until", "handover", "check", "sign"}
SECRETS = [
    (r"gh[pousr]_[A-Za-z0-9]{20,}|github_pat_\w{20,}|\bsk-[A-Za-z0-9_-]{16,}|AKIA[0-9A-Z]{16}|xox[abpr]-\S{10,}|-----BEGIN [A-Z ]*PRIVATE KEY", "疑似密钥"),
    (r"(?:/home/|/Users/|/root/|/tmp/|/mnt/|[A-Za-z]:\\)[^\s，。；、）)`]+", "本机路径"),
]


def git(*a, binary=False):
    r = subprocess.run(["git", "-c", "core.quotepath=off", *a], cwd=ROOT, capture_output=True)
    if r.returncode:
        raise RuntimeError(r.stderr.decode(errors="replace").strip())
    return r.stdout if binary else r.stdout.decode("utf-8", errors="replace")


def changes(base, head=None):
    """返回 [(状态, 路径)]。未指定 head 时，检查尚未提交的改动。"""
    mb = git("merge-base", base, head or "HEAD").strip()
    raw = git("diff", "--raw", "-z", "--no-renames", "--no-abbrev", mb, *([head] if head else [])).split("\0")
    out = []
    for meta, path in zip(raw[0::2], raw[1::2]):
        _, mode, _, _, st = meta.split(" ")
        out.append(("链接" if mode in ("120000", "160000") else st[0], path))
    if not head:
        # 以 / 结尾的是目录中的另一个 Git 仓库
        out += [("链接" if p.endswith("/") else "A", p) for p in git("ls-files", "--others", "--exclude-standard", "-z").split("\0") if p]
    return mb, out


def history(mb, head, paths, author):
    """合并后每个提交都会公开，因此逐个检查作者、删除过的文件和密钥。"""
    out, again = [], "请运行 python3 tools/hub.py submit，它会将改动合并为一个提交后重新推送"
    commits = git("rev-list", f"{mb}..{head}").split()
    size = int(git("rev-list", "--disk-usage", "--objects", f"{mb}..{head}"))
    if size > ATTACHED_BYTES + MAX_FILES * MAX_BYTES:
        out.append(f"提交历史合计 {size / 1_000_000:.1f} MB，超过上限，其中可能包含已删除或修改过的文件。{again}")
    for c in commits:
        parents, *mails = git("show", "-s", "--format=%P%n%ae%n%ce", c).split("\n")[:3]
        if len(parents.split()) > 1:
            out.append(f"包含合并提交。{again}")
            continue
        for m in mails:
            who = re.fullmatch(r"(?:\d+\+)?([^@+]+)@users\.noreply\.github\.com", m)
            if who and author and who[1].lower() != author.lower():
                out.append(f"有提交使用了其他账号。{again}")
        for line in git("diff-tree", "-r", "--root", "--no-commit-id", "--no-renames", "--raw", "--no-abbrev", "-z", c).split("\0")[1::2]:
            if line and line not in paths:
                out.append(f"有文件在提交过程中添加后又删除，或修改后又还原，这些内容仍会保留在公开历史中。{again}")
                break
        # 只有一个提交时，文件内容由后续检查覆盖，这里只检查提交说明
        text = git("show", *(["-s"] if len(commits) == 1 else []), "--format=%B%n%an%n%cn", "--no-ext-diff", "--no-textconv", c)
        for pat, what in SECRETS:
            if re.search(pat, text):
                out.append(f"有提交的内容或说明包含{what}，删除后仍会保留在公开历史中。{again}")
    return list(dict.fromkeys(out))


def bad_name(path):
    """附件的文件名是否会妨碍他人使用仓库。返回原因，没有问题则为空。"""
    if len(path) > 180:
        return "路径过长，请缩短文件名"
    for name in FILE_PATH.fullmatch(path)[3].split("/"):
        if re.search(r'[<>:"\\|?*\x00-\x1f\x7f\ufffd]', name) or name != name.strip(" ").rstrip(".") or re.fullmatch(r"(con|prn|aux|nul|conin\$|conout\$|com\d|lpt\d) *(\..*)?|git~1", name, re.I):
            return f"文件名“{name}”在 Windows 上无法使用，请改名"
        if any(unicodedata.category(c) == "Cf" for c in name):
            return f"文件名“{name}”含有看不见的字符，请改名"
        if re.fullmatch(r"__pycache__|.*\.py[co]", name, re.I):
            return f"“{name}”是 Python 编译后的文件，内容无法查看，请删除并只提交源代码"
        if name.lower().endswith(".hidden"):
            return "扩展名 .hidden 用于标记已隐藏的附件，请改名"
        if name.startswith("."):
            return f"“{name}”以点开头，可能被当作配置文件，请改名或删除"
        if re.fullmatch(r"(agents|claude|gemini)(\..*)?\.md", name, re.I):
            return f"“{name}”会被 AI 工具当作指令读取，请改名"
    return ""


def hidden_attachments(mb, head, diff):
    """维护者隐藏的附件：所属记录已隐藏，或原处保留了“文件名.hidden”。返回涉及的路径和说明。"""
    text = lambda p: git("show", f"{head}:{p}") if head else (ROOT / p).read_text(encoding="utf-8", errors="replace")
    done, says, state = set(), [], {p: st for st, p in diff}
    for path, st in state.items():
        m = FILE_PATH.fullmatch(path)
        if not m or st != "D":
            continue
        record, mark = f"problems/{m[1]}/entries/{m[2]}.md", path + ".hidden"
        if state.get(record) == "M" and is_hiding(mb, head, record):
            done.add(path)
        elif state.get(mark) == "A" and hidden_file(text(mark)):
            done |= {path, mark}
            says.append(f"{path}：隐藏附件，需要维护者审核")
    return done, says


def attachments(sizes, read, records):
    """检查附件。sizes 为 {路径: 字节数}，read 按路径读取内容，records 为本次新增记录的路径。返回 (errors, warns)。"""
    errors, warns, names = [], [], {}
    for problem, xid in dict.fromkeys(FILE_PATH.fullmatch(p).groups()[:2] for p in sizes):
        if f"problems/{problem}/entries/{xid}.md" not in records:
            errors.append(f"problems/{problem}/files/{xid}/：附件需要与所属的记录一起提交，目录名称为该记录的编号。为已发布的记录补充文件时，请提交新记录")
    if len(sizes) > MAX_ATTACHED:
        return errors + [f"每次最多提交 {MAX_ATTACHED} 个附件，当前为 {len(sizes)} 个，请打包后提交"], warns
    total = sum(sizes.values())
    if total > ATTACHED_BYTES:
        return errors + [f"附件合计 {total / 1_000_000:.1f} MB，上限为 {CONFIG['files_mb']} MB。较大的数据请存放在 Zenodo 等公开平台，并在记录中填写链接"], warns
    for path in sizes:
        why = bad_name(path)
        if why:
            errors.append(f"{path}：{why}")
            continue
        # 目录名称同样不能仅大小写不同
        for part in [path, *map(str, PurePosixPath(path).parents)]:
            same = names.setdefault(unicodedata.normalize("NFC", part).casefold(), part)
            if same != part:
                errors.append(f"{path}：{part} 与 {same} 仅大小写不同，部分系统无法同时保存，请改名")
                break
        try:
            text = read(path).decode("utf-8")
        except UnicodeDecodeError:
            continue
        for (pat, what), out in zip(SECRETS, (errors, warns)):  # 程序和数据中可能正常使用路径，因此只提示
            m = re.search(pat, text)
            if m:
                out.append(f"{path}：包含{what}（{m[0][:4]}…），请" + ("删除" if out is errors else "确认是否可以公开"))
    return errors, warns


def is_hiding(mb, head, path):
    """改动是否只是隐藏这条记录，与 hide 命令的结果完全一致。"""
    old = git("show", f"{mb}:{path}")
    new = git("show", f"{head}:{path}") if head else (ROOT / path).read_text(encoding="utf-8", errors="replace")
    try:
        h = parse(new)[0]
        return h.get("hidden") in REASONS and bool(re.fullmatch(r"\d{8}-\d{6}", str(h.get("hidden_at")))) and new.replace("\r\n", "\n") == hide(old, h["hidden"], h["hidden_at"])
    except ValueError:
        return False


def run_check(problem, name, entry):
    """运行课题指定的检查程序，只使用主仓库中的版本。"""
    f = ROOT / "problems" / problem / "tools" / name
    if not re.fullmatch(r"[a-z0-9_]+\.py", name) or not f.exists():
        return [f"check 指定的 {name} 不存在。新的检查程序需要单独提交 PR，经维护者审核后才能使用"]
    spec = importlib.util.spec_from_file_location(f"check_{problem.replace('-', '_')}_{f.stem}", f)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m.errors(entry) if hasattr(m, "errors") else [f"check 指定的 {name} 不是检查程序"]


def run(base, head=None, author=None, mine=False):
    """mine：提交前在本地检查，不检查中间的提交。
    返回 errors（必须修改）、human（需要维护者审核）、warns（建议）、added（新增记录）、files（附件数量）。"""
    errors, human, warns = [], [], []
    mb, diff = changes(base, head)
    if not diff:
        return dict(errors=["没有检测到改动"], human=[], warns=[], added=[], files=0)
    paths = {p for _, p in diff}
    done, says = hidden_attachments(mb, head, diff)
    human += says
    files = [(st, p) for st, p in diff if FILE_PATH.fullmatch(p) and p not in done]
    diff = [(st, p) for st, p in diff if not FILE_PATH.fullmatch(p)]
    if len(diff) > MAX_FILES:
        errors.append(f"每次最多提交 {MAX_FILES} 个文件（不含附件），当前为 {len(diff)} 个，请分批提交")
        diff = diff[:MAX_FILES]
    for m in [] if mine else history(mb, head or "HEAD", paths, author):
        errors.append(m)
    sizes = {}
    for st, path in files:
        if st == "链接":
            errors.append(f"{path}：不支持符号链接和嵌套的 Git 仓库")
        elif st != "A":
            errors.append(f"{path}：已发布的附件不能修改或删除。补充或更正请提交新记录。撤销修改：git checkout {mb[:10]} -- {path}")
        elif len(sizes) <= MAX_ATTACHED:
            # 文件名有问题时不读取，由后续检查说明原因
            sizes[path] = 0 if bad_name(path) else int(git("cat-file", "-s", f"{head}:{path}")) if head else (ROOT / path).stat().st_size
    new = {}
    for st, path in diff:
        back = f"撤销修改：git checkout {mb[:10]} -- {path}"
        if st == "链接":
            errors.append(f"{path}：不支持符号链接和嵌套的 Git 仓库")
        elif GENERATED.fullmatch(path):
            errors.append(f"{path}：此文件由程序自动生成，请勿修改。{back}（新文件请直接删除）")
        elif ENTRY_PATH.fullmatch(path) and st == "M" and is_hiding(mb, head, path):
            human.append(f"{path}：隐藏记录，需要维护者审核")
            folder = path.replace("/entries/", "/files/")[:-3]
            if git("ls-tree", "-r", "--name-only", head, "--", folder) if head else (ROOT / folder).exists():
                errors.append(f"{folder}/：记录已隐藏，附件需要一并删除。请使用 python3 tools/hub.py hide")
        elif ENTRY_PATH.fullmatch(path) and st != "A":
            errors.append(f"{path}：已发布的记录不能修改或删除。补充或更正请提交新记录。{back}")
        elif ENTRY_PATH.fullmatch(path):
            if (int(git("cat-file", "-s", f"{head}:{path}")) if head else (ROOT / path).stat().st_size) > MAX_BYTES:
                errors.append(f"{path}：文件过大，上限为 {MAX_BYTES // 1000} KB")
                continue
            data = git("cat-file", "blob", f"{head}:{path}", binary=True) if head else (ROOT / path).read_bytes()
            try:
                new[path] = data.decode("utf-8")
            except UnicodeDecodeError:
                errors.append(f"{path}：不是文本文件")
        elif re.match(r"problems/[^/]+/entries/", path):
            errors.append(f"{path}：entries 目录只能存放研究记录，文件名只能包含小写英文字母、数字和连字符。请使用 python3 tools/hub.py write 创建文件")
        elif re.match(r"problems/[^/]+/files/", path):
            errors.append(f"{path}：附件应存放在 problems/课题/files/记录编号/ 目录中")
        else:
            human.append(f"{path}：不是研究记录，需要维护者审核。如果并非有意修改，请撤销")
    e, warned = attachments(sizes, lambda p: git("cat-file", "blob", f"{head}:{p}", binary=True) if head else (ROOT / p).read_bytes(), new)
    errors += e
    if not head:
        for path in git("ls-files", "--others", "--ignored", "--exclude-standard", "-z", "--", "problems/*/files/*").split("\0"):
            if path and "__pycache__" not in path:
                errors.append(f"{path}：此文件被 Git 的忽略规则排除，不会提交。请改名或删除")
    e, h, w, added = entries(read_files(), new, author)
    return dict(errors=errors + e, human=human + h, warns=warned + w, added=added, files=len(sizes))


def entries(files, new, author, system=()):
    """检查新记录的内容。网页提交也使用此函数，system 为程序填写的字段。"""
    errors, human, warns, added = [], [], [], []
    w = World({**files, **new})
    for path, t in new.items():
        say = lambda x: errors.append(f"{path}：{x}")
        for pat, what in SECRETS:
            for m in re.finditer(pat, t):
                say(f"包含{what}（{m[0][:4]}…），请删除")
        if path in w.bad:
            say(w.bad[path])
            continue
        if path in w.twice or (path in new and any(p != path and ENTRY_PATH.fullmatch(p)[2] == ENTRY_PATH.fullmatch(path)[2] for p in files)):
            say("编号已存在，请更换")
            continue
        x = w.entries[ENTRY_PATH.fullmatch(path)[2]]
        check_entry(w, x, say, lambda m: human.append(f"{path}：{m}"), lambda m: warns.append(f"{path}：{m}"), author, system)
        for problem, name in w.checks(x.id):
            for m in run_check(problem, name, x):
                say(m)
        added.append(dict(id=x.id, path=path, problem=x.problem))
    return errors, human, warns, added


def check_entry(w, x, say, human, warn, author, system):
    odd = set(x.head) - FIELDS - set(system)
    if odd:
        say(f"存在无法识别的字段：{'、'.join(sorted(odd))}，请删除")
    # 作者
    by = x.get("by")
    if not by:
        say("by 应填写提交者的 GitHub 账号")
    elif author and by.lower() != author.lower():
        say(f"by 填写的是 {by}，但提交账号是 {author}，两者必须一致")
    if STAMPED.fullmatch(x.id) and x.login != by.lower():
        say("文件名中的账号与 by 不一致，请使用 python3 tools/hub.py write 创建文件")
    if not re.fullmatch(r"\d{8}-\d{6}", x.at):
        say("at 是由工具填写的创建时间。请使用 python3 tools/hub.py write 创建文件")
    elif x.at > f"{datetime.now(timezone.utc) + timedelta(minutes=10):%Y%m%d-%H%M%S}":
        say("at 不能晚于当前时间")
    if sum(e.at[:8] == x.at[:8] and e.get("by").lower() == by.lower() for e in w.entries.values()) > CONFIG["per_day"]:
        human(f"该账号当天提交超过 {CONFIG['per_day']} 条，需要维护者审核")
    if not x.get("ai"):
        say("ai 应填写所用模型的名称和版本；未使用 AI 时填写“未使用”")
    if x.get("decided") not in DECIDED:
        say("decided 只能是 human（用户指定方向）或 ai（AI 自行选择）")
    # 内容
    if not x.title:
        say("缺少标题。请用一行“# 结论”概括内容")
    elif len(x.title) > 120:
        say(f"标题过长（{len(x.title)} 字），上限为 120 字")
    elif len(x.title) > 45:
        warn(f"标题较长（{len(x.title)} 字），建议不超过 45 字，细节写入正文")
    for name, text in [("标题", x.title), *x.parts.items(), *[(k, x.get(k)) for k in x.head]]:
        m = re.search(r"【[^】]{0,80}】", text)
        if m:
            say(f"“{name}”中有未填写的内容：{m[0]}")
    for s in ["研究过程", "依据", "不确定之处"] if x.claim or x.get("about") or "依据" in x.parts else ["待解决"]:
        if len(x.parts.get(s, "")) < 4:
            say(f"“{s}”未填写或内容过短" + ("。提出问题时需要说明待解决的内容" if s == "待解决" else ""))
    # 上级记录
    up = x.get("from")
    if not up:
        if x.id != x.problem:
            say("from 未填写。除课题本身外，每条记录都需要指定上级记录")
        else:
            human("新课题需要两名维护者同意")
    elif up not in w.entries:
        say(f"from 指定的 {up} 不存在")
    elif w.entries[up].problem != x.problem:
        say(f"from 必须属于同一课题。引用其他课题的记录请使用 uses")
    elif x.id in w.chain(up):
        say("from 形成了循环")
    for s in x.list("skips"):
        if up in w.entries and s not in {k for u in w.chain(up) for k in [u, *[c.id for c in w.children(u)]]}:
            say(f"skips 中的 {s} 不在上级记录的范围内")
    if x.list("skips") and len(x.parts.get("排除的记录", "")) < 8:
        say("使用 skips 时，需要在“排除的记录”一节说明原因")
    for k in dict.fromkeys([up, x.get("about"), *x.list("uses")]):
        if k in w.entries and w.entries[k].hidden:
            say(f"{k} 已由维护者隐藏，不能引用、验证或继续研究")
    # 引用
    for u in x.list("uses"):
        if u not in w.entries:
            say(f"uses 中的 {u} 不存在。没有引用时填写 []")
        elif u == x.id or w.entries[u].at > x.at:
            say(f"uses 中的 {u} 晚于本记录，不能引用")
        else:
            cited = [*x.list("uses"), x.get("about"), x.id]
            for r in w.replies.get(u, []):
                if r.at < x.at and r.id not in cited:
                    warn(f"引用的 {u} 已有验证记录：“{r.title}”。请先阅读（python3 tools/hub.py read {r.id}），如有引用请加入 uses")
    # 验证
    a, res = x.get("about"), x.get("result")
    if bool(a) != bool(res):
        say("about 和 result 必须同时填写，或同时留空")
    elif a:
        if a not in w.entries or a == x.id:
            say("about 应填写被验证记录的编号")
        elif w.entries[a].at > x.at:
            say("about 指定的记录晚于本记录")
        elif res not in RESULTS:
            say("result 只能是 holds（一致）、fails（不一致）、partly（部分一致）或 replaces（作者更新）")
        elif res == "replaces" and not w.may_replace(a, by):
            say("replaces 只能由原作者或 handover 中指定的账号使用。其他情况请使用 fails，或提交后续研究")
        elif res != "replaces":
            if len(x.get("redid")) < 6:
                say("redid 应说明实际验证的范围")
            if res == "holds" and w.entries[a].claim and w.entries[a].get("by").lower() == by.lower():
                warn("这是对自己结果的验证，可以提交，但不计为他人验证")
    if x.get("until") and not re.fullmatch(r"\d{4}-\d{2}-\d{2}", x.get("until")):
        say("until 的日期格式为 2026-12-31")
    if any(o.title == x.title and o.id != x.id for o in w.entries.values()):
        warn("已有标题相同的记录，请确认是否重复")
