"""提交前和提交后使用的检查程序。提交的内容只作为文字读取，不会运行。"""
import importlib.util, re, subprocess, unicodedata
import claims, methods
from datetime import datetime, timedelta, timezone
from pathlib import PurePosixPath
from lib import archived, CONFIG, ROOT, RESULTS, REASONS, DECIDED, KINDS, ENTRY_PATH, FILE_PATH, STAMPED, World, hidden_file, hide, language, parse, read_files, tr, word

MAX_FILES, MAX_BYTES = 40, 100_000
MAX_ATTACHED, ATTACHED_BYTES = 1000, CONFIG["files_mb"] * 1_000_000  # 每次提交的附件数量和总大小
GENERATED = re.compile(r"state\.json|people/.+|(?:archive|community)/pages/.+|problems/[a-z0-9-]+/README(\.zh)?\.md|problems/[a-z0-9-]+/pages/.+")
FIELDS = {"by", "ai", "decided", "at", "from", "uses", "skips", "about", "result", "redid", "call", "ongoing", "until", "handover", "check", "sign", "title_en", "title_zh", "moved_by", "source", "paper", "kind", "pool"}
LINK = re.compile(r"https://[^\s<>()\[\]|\"'`]+")  # 会直接写入页面的链接
SECRETS = [
    (r"gh[pousr]_[A-Za-z0-9]{20,}|github_pat_\w{20,}|\bsk-[A-Za-z0-9_-]{16,}|AKIA[0-9A-Z]{16}|xox[abpr]-\S{10,}|-----BEGIN [A-Z ]*PRIVATE KEY", ("疑似密钥", "what appears to be a secret key")),
    (r"(?:/home/|/Users/|/root/|/tmp/|/mnt/|[A-Za-z]:\\)[^\s，。；、）)`]+", ("本机路径", "a local file path")),
]


def at(path, text):
    """在说明前注明文件。"""
    return tr(f"{path}：{text}", f"{path}: {text}")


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


def history(mb, head, paths, author, moved):
    """合并后每个提交都会公开，因此逐个检查作者、删除过的文件和密钥。moved 为 {原作者: 代为搬入的记录编号}。"""
    out, again = [], tr("请运行 python3 tools/hub.py submit，它会将改动合并为一个提交后重新推送", "Run python3 tools/hub.py submit, which combines the changes into one commit and pushes again")
    commits = git("rev-list", f"{mb}..{head}").split()
    size = int(git("rev-list", "--disk-usage", "--objects", f"{mb}..{head}"))
    if size > ATTACHED_BYTES + MAX_FILES * MAX_BYTES:
        out.append(tr(f"提交历史合计 {size / 1_000_000:.1f} MB，超过上限，其中可能包含已删除或修改过的文件。{again}", f"The commit history totals {size / 1_000_000:.1f} MB, which exceeds the limit. It may contain files that were later deleted or changed. {again}"))
    for c in commits:
        parents, *mails = git("show", "-s", "--format=%P%n%ae%n%ce", c).split("\n")[:3]
        if len(parents.split()) > 1:
            out.append(tr(f"包含合并提交。{again}", f"The branch contains a merge commit. {again}"))
            continue
        for m in mails[1:] if moved_commit(c, mails, author, moved) else mails:
            who = re.fullmatch(r"(?:\d+\+)?([^@+]+)@users\.noreply\.github\.com", m)
            if who and author and who[1].lower() != author.lower():
                out.append(tr(f"有提交使用了其他账号。{again}", f"A commit was made with another account. {again}"))
        for line in git("diff-tree", "-r", "--root", "--no-commit-id", "--no-renames", "--raw", "--no-abbrev", "-z", c).split("\0")[1::2]:
            if line and line not in paths:
                out.append(tr(f"有文件在提交过程中添加后又删除，或修改后又还原，这些内容仍会保留在公开历史中。{again}", f"A file was added and then deleted, or changed and then restored, between commits. Its content would remain in the public history. {again}"))
                break
        # 只有一个提交时，文件内容由后续检查覆盖，这里只检查提交说明
        text = git("show", *(["-s"] if len(commits) == 1 else []), "--format=%B%n%an%n%cn", "--no-ext-diff", "--no-textconv", c)
        for pat, what in SECRETS:
            if re.search(pat, text):
                out.append(tr(f"有提交的内容或说明包含{tr(*what)}，删除后仍会保留在公开历史中。{again}", f"The content or message of a commit contains {tr(*what)}, which would remain in the public history even if deleted. {again}"))
    return list(dict.fromkeys(out))


def moved_commit(c, mails, author, moved):
    """代为搬入的提交：作者是原作者，提交者是搬入的人，且只新增原作者的记录和附件。"""
    who = [re.fullmatch(r"(?:\d+\+)?([^@+]+)@users\.noreply\.github\.com", m) for m in mails]
    if not all(who) or not author or who[1][1].lower() != author.lower():
        return False
    ids = moved.get(who[0][1].lower(), set())
    names = [p for p in git("diff-tree", "-r", "--no-commit-id", "--name-only", "-z", c).split("\0") if p]
    return bool(names) and all((m := ENTRY_PATH.fullmatch(p) or FILE_PATH.fullmatch(p)) and m[2] in ids for p in names)


def bad_name(path):
    """附件的文件名是否会妨碍他人使用仓库。返回原因，没有问题则为空。"""
    if len(path) > 180:
        return tr("路径过长，请缩短文件名", "the path is too long; shorten the file name")
    for name in FILE_PATH.fullmatch(path)[3].split("/"):
        if re.search(r'[<>:"\\|?*\x00-\x1f\x7f\ufffd]', name) or name != name.strip(" ").rstrip(".") or re.fullmatch(r"(con|prn|aux|nul|conin\$|conout\$|com\d|lpt\d) *(\..*)?|git~1", name, re.I):
            return tr(f"文件名“{name}”在 Windows 上无法使用，请改名", f"the file name “{name}” cannot be used on Windows; rename it")
        if any(unicodedata.category(c) == "Cf" for c in name):
            return tr(f"文件名“{name}”含有看不见的字符，请改名", f"the file name “{name}” contains invisible characters; rename it")
        if re.fullmatch(r"__pycache__|.*\.py[co]", name, re.I):
            return tr(f"“{name}”是 Python 编译后的文件，内容无法查看，请删除并只提交源代码", f"“{name}” is a compiled Python file whose content cannot be read; delete it and submit only the source code")
        if name.lower().endswith(".hidden"):
            return tr("扩展名 .hidden 用于标记已隐藏的附件，请改名", "the extension .hidden marks hidden attachments; rename the file")
        if name.startswith("."):
            return tr(f"“{name}”以点开头，可能被当作配置文件，请改名或删除", f"“{name}” starts with a dot and may be treated as a configuration file; rename or delete it")
        if re.fullmatch(r"(agents|claude|gemini)(\..*)?\.md", name, re.I):
            return tr(f"“{name}”会被 AI 工具当作指令读取，请改名", f"“{name}” would be read as instructions by AI tools; rename it")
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
            says.append(at(path, tr("隐藏附件，需要维护者审核", "hides an attachment; review by a maintainer is required")))
    return done, says


def committed_claim(x, base):
    """PR 引用的旧方法只读受信任的基线。工作区草稿不能补全远端缺失的文件。"""
    path = methods.attachment(x)
    paths = (path, methods.example(x))
    listing = git("ls-tree", "-z", base, "--", *paths, path + ".hidden")
    blobs = {s.split("\t")[1]: s.split("\t")[0] for s in listing.split("\0") if s}
    if path + ".hidden" in blobs:
        return None
    for name in paths:
        if name in blobs and blobs[name].startswith("100"):
            if int(git("cat-file", "-s", f"{base}:{name}")) > claims.MAX_BYTES:
                raise ValueError(tr("方法定义超过 64 KiB", "Method definition exceeds 64 KiB"))
            return claims.loads(git("cat-file", "blob", f"{base}:{name}", binary=True)), name
    return None


def attachments(sizes, read, records, human=None, base=None):
    """检查附件。sizes 为 {路径: 字节数}，read 按路径读取内容，records 为本次新增记录的路径。返回 (errors, warns)。"""
    errors, warns, names, docs = [], [], {}, {}
    for problem, xid in dict.fromkeys(FILE_PATH.fullmatch(p).groups()[:2] for p in sizes):
        if f"problems/{problem}/entries/{xid}.md" not in records:
            errors.append(tr(f"problems/{problem}/files/{xid}/：附件需要与所属的记录一起提交，目录名称为该记录的编号。为已发布的记录补充文件时，请提交新记录", f"problems/{problem}/files/{xid}/: attachments must be submitted together with their record, in a directory named after the record ID. To add files to a published record, submit a new record"))
    if len(sizes) > MAX_ATTACHED:
        return errors + [tr(f"每次最多提交 {MAX_ATTACHED} 个附件，当前为 {len(sizes)} 个，请打包后提交", f"A submission may contain at most {MAX_ATTACHED} attachments; this one has {len(sizes)}. Pack them into an archive")], warns
    total = sum(sizes.values())
    if total > ATTACHED_BYTES:
        return errors + [tr(f"附件合计 {total / 1_000_000:.1f} MB，上限为 {CONFIG['files_mb']} MB。较大的数据请存放在 Zenodo 等公开平台，并在记录中填写链接", f"The attachments total {total / 1_000_000:.1f} MB; the limit is {CONFIG['files_mb']} MB. Store larger data on a public platform such as Zenodo and link to it in the record")], warns
    for path in sizes:
        why = bad_name(path)
        if why:
            errors.append(at(path, why))
            continue
        # 目录名称同样不能仅大小写不同
        for part in [path, *map(str, PurePosixPath(path).parents)]:
            same = names.setdefault(unicodedata.normalize("NFC", part).casefold(), part)
            if same != part:
                errors.append(at(path, tr(f"{part} 与 {same} 仅大小写不同，部分系统无法同时保存，请改名", f"{part} and {same} differ only in letter case, which some systems cannot store; rename one of them")))
                break
        data = read(path)
        m = FILE_PATH.fullmatch(path)
        if m[3].casefold() == "claim.json":
            if m[3] != "claim.json":
                errors.append(at(path, tr("请使用小写文件名 claim.json", "Use the lowercase filename claim.json")))
            else:
                try:
                    docs[m[2]] = claims.loads(data), path
                except ValueError as exc:
                    errors.append(at(path, str(exc)))
        try:
            text = data.decode("utf-8")
        except UnicodeDecodeError:
            continue
        for (pat, what), out in zip(SECRETS, (errors, warns)):  # 程序和数据中可能正常使用路径，因此只提示
            m = re.search(pat, text)
            if m:
                out.append(at(path, tr(f"包含{tr(*what)}（{m[0][:4]}…），请" + ("删除" if out is errors else "确认是否可以公开"), f"contains {tr(*what)} ({m[0][:4]}…); " + ("delete it" if out is errors else "confirm that it can be made public"))))
    # PR 文件来自提交对象，不能从当前工作目录读取。允许在同一批中定义并引用方法。
    if docs and not errors:
        w = World({**read_files(), **records})

        def load(x):
            if x.path in records:
                return docs.get(x.id)
            return committed_claim(x, base) if base else methods.document(x)

        for xid, (doc, path) in docs.items():
            if xid in w.entries:
                try:
                    x = w.entries[xid]
                    method = methods.resolve(w, x, doc, load)
                    target = x.get("about")
                    if human is not None and method and target in w.entries and x.get("result") != "replaces":
                        previous = load(w.entries[target])
                        if doc["method"].get("ref") == target or (previous and previous[0].get("method") == doc["method"]):
                            human.append(at(path, tr("沿用验证对象的计算方法，请维护者核对独立证据及验证范围",
                                                     "Reuses the method under review. A maintainer must check independent evidence and scope")))
                except (ValueError, OSError) as exc:
                    errors.append(at(path, str(exc)))
    return errors, warns


def is_hiding(mb, head, path):
    """改动是否只是隐藏这条记录，与 hide 命令的结果完全一致。"""
    old = git("show", f"{mb}:{path}")
    new = git("show", f"{head}:{path}") if head else (ROOT / path).read_text(encoding="utf-8", errors="replace")
    try:
        h = parse(new)[0]
        return h.get("hidden") in REASONS.values() and bool(re.fullmatch(r"\d{8}-\d{6}", str(h.get("hidden_at")))) and new.replace("\r\n", "\n") == hide(old, h["hidden"], h["hidden_at"])
    except ValueError:
        return False


def run_check(problem, name, entry):
    """运行课题指定的检查程序，只使用主仓库中的版本。"""
    f = ROOT / "problems" / problem / "tools" / name
    if not re.fullmatch(r"[a-z0-9_]+\.py", name) or not f.exists():
        return [tr(f"check 指定的 {name} 不存在。新的检查程序需要单独提交 PR，经维护者审核后才能使用", f"The program {name} given in check does not exist. Submit a new check program in a separate pull request; it can be used after review by a maintainer")]
    spec = importlib.util.spec_from_file_location(f"check_{problem.replace('-', '_')}_{f.stem}", f)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m.errors(entry) if hasattr(m, "errors") else [tr(f"check 指定的 {name} 不是检查程序", f"The program {name} given in check is not a check program")]


def run(base, head=None, author=None, mine=False):
    """mine：提交前在本地检查，不检查中间的提交。
    返回 errors（必须修改）、human（需要维护者审核）、warns（建议）、added（新增记录）、files（附件数量）。"""
    errors, human, warns = [], [], []
    mb, diff = changes(base, head)
    if not diff:
        return dict(errors=[tr("没有检测到改动", "No changes were found")], human=[], warns=[], added=[], files=0)
    paths = {p for _, p in diff}
    done, says = hidden_attachments(mb, head, diff)
    human += says
    files = [(st, p) for st, p in diff if FILE_PATH.fullmatch(p) and p not in done]
    diff = [(st, p) for st, p in diff if not FILE_PATH.fullmatch(p)]
    if len(diff) > MAX_FILES:
        errors.append(tr(f"每次最多提交 {MAX_FILES} 个文件（不含附件），当前为 {len(diff)} 个，请分批提交", f"A submission may contain at most {MAX_FILES} files, not counting attachments; this one has {len(diff)}. Split it into several submissions"))
        diff = diff[:MAX_FILES]
    sizes = {}
    for st, path in files:
        back = tr("撤销修改：", "To undo the change: ") + f"git checkout {mb[:10]} -- {path}"
        if st == "链接":
            errors.append(at(path, tr("不支持符号链接和嵌套的 Git 仓库", "symbolic links and nested Git repositories are not supported")))
        elif st != "A":
            errors.append(at(path, tr(f"已发布的附件不能修改或删除。补充或更正请提交新记录。{back}", f"published attachments cannot be changed or deleted. Submit additions and corrections as a new record. {back}")))
        elif len(sizes) <= MAX_ATTACHED:
            # 文件名有问题时不读取，由后续检查说明原因
            sizes[path] = 0 if bad_name(path) else int(git("cat-file", "-s", f"{head}:{path}")) if head else (ROOT / path).stat().st_size
    new = {}
    for st, path in diff:
        back = tr("撤销修改：", "To undo the change: ") + f"git checkout {mb[:10]} -- {path}"
        if st == "链接":
            errors.append(at(path, tr("不支持符号链接和嵌套的 Git 仓库", "symbolic links and nested Git repositories are not supported")))
        elif GENERATED.fullmatch(path):
            errors.append(at(path, tr(f"此文件由程序自动生成，请勿修改。{back}（新文件请直接删除）", f"this file is generated automatically and must not be changed. {back} (delete the file if it is new)")))
        elif ENTRY_PATH.fullmatch(path) and st == "M" and is_hiding(mb, head, path):
            human.append(at(path, tr("隐藏记录，需要维护者审核", "hides a record; review by a maintainer is required")))
            folder = path.replace("/entries/", "/files/")[:-3]
            if git("ls-tree", "-r", "--name-only", head, "--", folder) if head else (ROOT / folder).exists():
                errors.append(at(f"{folder}/", tr("记录已隐藏，附件需要一并删除。请使用 python3 tools/hub.py hide", "the record is hidden, so its attachments must be deleted as well. Use python3 tools/hub.py hide")))
        elif ENTRY_PATH.fullmatch(path) and st != "A":
            errors.append(at(path, tr(f"已发布的记录不能修改或删除。补充或更正请提交新记录。{back}", f"published records cannot be changed or deleted. Submit additions and corrections as a new record. {back}")))
        elif ENTRY_PATH.fullmatch(path):
            if (int(git("cat-file", "-s", f"{head}:{path}")) if head else (ROOT / path).stat().st_size) > MAX_BYTES:
                errors.append(at(path, tr(f"文件过大，上限为 {MAX_BYTES // 1000} KB", f"the file is too large; the limit is {MAX_BYTES // 1000} KB")))
                continue
            data = git("cat-file", "blob", f"{head}:{path}", binary=True) if head else (ROOT / path).read_bytes()
            try:
                new[path] = data.decode("utf-8")
            except UnicodeDecodeError:
                errors.append(at(path, tr("不是文本文件", "not a text file")))
        elif re.match(r"problems/[^/]+/entries/", path):
            errors.append(at(path, tr("entries 目录只能存放研究记录，文件名只能包含小写英文字母、数字和连字符。请使用 python3 tools/hub.py write 创建文件", "the entries directory may contain only records, and file names may contain only lowercase letters, digits and hyphens. Create the file with python3 tools/hub.py write")))
        elif re.match(r"problems/[^/]+/files/", path):
            errors.append(at(path, tr("附件应存放在 problems/课题/files/记录编号/ 目录中", "attachments belong in problems/TOPIC/files/RECORD-ID/")))
        else:
            human.append(at(path, tr("不是研究记录，需要维护者审核。如果并非有意修改，请撤销", "not a record, so review by a maintainer is required. If the change was not intended, undo it")))
    moved = {}
    for path, t in new.items():
        try:
            h = parse(t)[0]
        except ValueError:
            continue
        if h.get("moved_by"):
            moved.setdefault(str(h.get("by")).lower(), set()).add(ENTRY_PATH.fullmatch(path)[2])
    for m in [] if mine else history(mb, head or "HEAD", paths, author, moved):
        errors.append(m)
    e, warned = attachments(sizes, lambda p: git("cat-file", "blob", f"{head}:{p}", binary=True) if head else (ROOT / p).read_bytes(),
                            new, human=human, base=base if head else None)
    errors += e
    if not head:
        for path in git("ls-files", "--others", "--ignored", "--exclude-standard", "-z", "--", "problems/*/files/*").split("\0"):
            if path and "__pycache__" not in path:
                errors.append(at(path, tr("此文件被 Git 的忽略规则排除，不会提交。请改名或删除", "this file is excluded by Git ignore rules and would not be submitted; rename or delete it")))
    e, h, w, added = entries(read_files(), new, author)
    return dict(errors=errors + e, human=human + h, warns=warned + w, added=added, files=len(sizes))


def entries(files, new, author, system=()):
    """检查新记录的内容。网页提交也使用此函数，system 为程序填写的字段。"""
    errors, human, warns, added = [], [], [], []
    w = World({**files, **new})
    for path, t in new.items():
        say = lambda x: errors.append(at(path, x))
        for pat, what in SECRETS:
            for m in re.finditer(pat, t):
                say(tr(f"包含{tr(*what)}（{m[0][:4]}…），请删除", f"contains {tr(*what)} ({m[0][:4]}…); delete it"))
        if path in w.bad:
            say(w.bad[path])
            continue
        if path in w.twice or (path in new and any(p != path and ENTRY_PATH.fullmatch(p)[2] == ENTRY_PATH.fullmatch(path)[2] for p in files)):
            say(tr("编号已存在，请更换", "this ID already exists; choose another one"))
            continue
        x = w.entries[ENTRY_PATH.fullmatch(path)[2]]
        if archived(x.problem):
            say(tr("归档资料不接受研究投稿。请在活跃课题下引用原文。", "This archive is read-only. Cite it in an active topic."))
            continue
        check_entry(w, x, say, lambda m: human.append(at(path, m)), lambda m: warns.append(at(path, m)), author, system)
        for problem, name in w.checks(x.id):
            for m in run_check(problem, name, x):
                say(m)
        added.append(dict(id=x.id, path=path, problem=x.problem))
    return errors, human, warns, added


def check_entry(w, x, say, human, warn, author, system):
    odd = set(x.head) - FIELDS - set(system)
    if odd:
        say(tr(f"存在无法识别的字段：{'、'.join(sorted(odd))}，请删除", f"unrecognized fields: {', '.join(sorted(odd))}; delete them"))
    # 作者
    by = x.get("by")
    if not by:
        say(tr("by 应填写提交者的 GitHub 账号", "by must be the GitHub username of the submitter"))
    elif x.get("moved_by"):
        if author and x.get("moved_by").lower() != author.lower():
            say(tr("moved_by 必须是提交账号", "moved_by must be the submitting account"))
        if not LINK.fullmatch(x.get("source")):
            say(tr("代为搬入的记录需要在 source 中填写以 https:// 开头的原链接，其中的括号写成 %28 和 %29", "a moved record needs the original link, starting with https://, in source; write parentheses in it as %28 and %29"))
        human(tr("代为搬入他人的记录，需要维护者审核", "moves a record on behalf of its author; review by a maintainer is required"))
    elif author and by.lower() != author.lower():
        say(tr(f"by 填写的是 {by}，但提交账号是 {author}，两者必须一致", f"by is {by}, but the submitting account is {author}; they must match"))
    if x.get("paper") and not LINK.fullmatch(x.get("paper").rpartition(" | ")[2]):
        say(tr("paper 的格式为“论文标题 | 链接”，链接中的括号写成 %28 和 %29", "paper must be written as “title | link”; write parentheses in the link as %28 and %29"))
    if x.get("kind") and x.get("kind") not in KINDS:
        say(tr(f"kind 只能是：{'、'.join(KINDS)}", f"kind must be one of: {', '.join(KINDS)}"))
    if x.get("pool"):
        human(tr("题库的分组，需要维护者审核", "a group of the question pool; review by a maintainer is required"))
    if STAMPED.fullmatch(x.id) and x.login != by.lower():
        say(tr("文件名中的账号与 by 不一致，请使用 python3 tools/hub.py write 创建文件", "the username in the file name does not match by; create the file with python3 tools/hub.py write"))
    if not re.fullmatch(r"\d{8}-\d{6}", x.at):
        say(tr("at 是由工具填写的创建时间。请使用 python3 tools/hub.py write 创建文件", "at is the creation time filled in by the tool; create the file with python3 tools/hub.py write"))
    elif x.at > f"{datetime.now(timezone.utc) + timedelta(minutes=10):%Y%m%d-%H%M%S}":
        say(tr("at 不能晚于当前时间", "at may not be later than the current time"))
    if sum(e.at[:8] == x.at[:8] and e.get("by").lower() == by.lower() for e in w.entries.values()) > CONFIG["per_day"]:
        human(tr(f"该账号当天提交超过 {CONFIG['per_day']} 条，需要维护者审核", f"this account has submitted more than {CONFIG['per_day']} records today; review by a maintainer is required"))
    if not x.get("ai"):
        say(tr("ai 应填写所用模型的名称和版本；未使用 AI 时填写“未使用”", "ai must be the name and version of the model used, or “none” if no AI was used"))
    if x.get("decided") not in DECIDED:
        say(tr("decided 只能是 human（用户指定方向）或 ai（AI 自行选择）", "decided must be human (the user chose the direction) or ai (the AI chose it)"))
    # 内容
    if not x.title:
        say(tr("缺少标题。请用一行“# 结论”概括内容", "the title is missing; summarize the content in one line starting with “# ”"))
    limit, better = (120, 45) if language(x.title) == "zh" else (240, 150)
    if len(x.title) > limit:
        say(tr(f"标题过长（{len(x.title)} 字），上限为 {limit} 字", f"the title is too long ({len(x.title)} characters); the limit is {limit}"))
    elif len(x.title) > better:
        warn(tr(f"标题较长（{len(x.title)} 字），建议不超过 {better} 字，细节写入正文", f"the title is long ({len(x.title)} characters); keep it under {better} and move details to the text"))
    for name, text in [("标题", x.title), *x.parts.items(), *[(k, x.get(k)) for k in x.head]]:
        m = re.search(r"【[^】]{0,80}】", text)
        if m:
            say(tr(f"“{name}”中有未填写的内容：{m[0]}", f"“{word(name)}” contains a placeholder that was not filled in: {m[0]}"))
    old = w.entries.get(x.get("about"))
    asks = x.get("result") == "replaces" and old and not old.claim  # 问题的更新版本仍然可以是问题
    for s in ["研究过程", "依据", "不确定之处"] if x.claim or x.get("about") and not asks or "依据" in x.parts else ["待解决"]:
        if len(x.parts.get(s, "")) < 4:
            say(tr(f"“{s}”未填写或内容过短" + ("。提出问题时需要说明待解决的内容" if s == "待解决" else ""), f"“{word(s)}” is missing or too short" + ("; a question must state what is to be solved" if s == "待解决" else "")))
    # 上级记录
    up = x.get("from")
    if not up:
        if x.id != x.problem:
            say(tr("from 未填写。除课题本身外，每条记录都需要指定上级记录", "from is empty; every record except the topic itself needs a parent record"))
        else:
            human(tr("新课题需要维护者审核", "a new topic requires review by a maintainer"))
    elif up not in w.entries:
        say(tr(f"from 指定的 {up} 不存在", f"the record {up} given in from does not exist"))
    elif w.entries[up].problem != x.problem:
        say(tr(f"from 必须属于同一课题。引用其他课题的记录请使用 uses", "from must refer to a record in the same topic; to cite a record in another topic, use uses"))
    elif x.id in w.chain(up):
        say(tr("from 形成了循环", "from forms a loop"))
    for s in x.list("skips"):
        if up in w.entries and s not in {k for u in w.chain(up) for k in [u, *[c.id for c in w.children(u)]]}:
            say(tr(f"skips 中的 {s} 不在上级记录的范围内", f"{s} in skips is not among the parent records or their results"))
    if x.list("skips") and len(x.parts.get("排除的记录", "")) < 8:
        say(tr("使用 skips 时，需要在“排除的记录”一节说明原因", "when skips is used, give the reason in the section “Excluded records”"))
    for k in dict.fromkeys([up, x.get("about"), *x.list("uses")]):
        if k in w.entries and w.entries[k].hidden:
            say(tr(f"{k} 已由维护者隐藏，不能引用、验证或继续研究", f"{k} was hidden by a maintainer and cannot be cited, verified or extended"))
    # 引用
    for u in x.list("uses"):
        if u not in w.entries:
            say(tr(f"uses 中的 {u} 不存在。没有引用时填写 []", f"{u} in uses does not exist; if nothing is cited, enter []"))
        elif u == x.id or w.entries[u].at > x.at:
            say(tr(f"uses 中的 {u} 晚于本记录，不能引用", f"{u} in uses is later than this record and cannot be cited"))
        else:
            cited = [*x.list("uses"), x.get("about"), x.id]
            for r in w.replies.get(u, []):
                if r.at < x.at and r.id not in cited:
                    warn(tr(f"引用的 {u} 已有验证记录：“{r.title}”。请先阅读（python3 tools/hub.py read {r.id}），如有引用请加入 uses", f"the cited record {u} has a verification: “{r.name()}”. Read it first (python3 tools/hub.py read {r.id}), and add it to uses if you cite it"))
    # 验证
    a, res = x.get("about"), x.get("result")
    if bool(a) != bool(res):
        say(tr("about 和 result 必须同时填写，或同时留空", "about and result must both be filled in or both be empty"))
    elif a:
        if a not in w.entries or a == x.id:
            say(tr("about 应填写被验证记录的编号", "about must be the ID of the record being verified"))
        elif w.entries[a].at > x.at:
            say(tr("about 指定的记录晚于本记录", "the record given in about is later than this record"))
        elif res not in RESULTS:
            say(tr("result 只能是 holds（一致）、fails（不一致）、partly（部分一致）或 replaces（作者更新）", "result must be holds (agrees), fails (disagrees), partly (partly agrees) or replaces (updated by the author)"))
        elif res == "replaces" and not w.may_replace(a, by):
            say(tr("replaces 只能由原作者或 handover 中指定的账号使用。其他情况请使用 fails，或提交后续研究", "replaces may only be used by the original author or an account listed in handover; otherwise use fails or submit follow-up research"))
        elif res != "replaces":
            if len(x.get("redid")) < 6:
                say(tr("redid 应说明实际验证的范围", "redid must state what was actually verified"))
            if res == "holds" and w.entries[a].claim and w.entries[a].get("by").lower() == by.lower():
                warn(tr("这是对自己结果的验证，可以提交，但不计为他人验证", "this verifies your own result; it can be submitted but does not count as verification by others"))
            if res == "holds" and w.entries[a].ongoing:
                warn(tr(f"{a} 是长期问题，不会自动标为已解决。提交进展请使用 --from {a}", f"{a} is a long-term question and is not marked as solved automatically; to submit progress, use --from {a}"))
    if x.get("ongoing") and (x.get("ongoing") != "yes" or x.claim):
        say(tr("ongoing 只能用于问题，值为 yes", "ongoing may only be used for questions, with the value yes"))
    if x.get("until") and not re.fullmatch(r"\d{4}-\d{2}-\d{2}", x.get("until")):
        say(tr("until 的日期格式为 2026-12-31", "until must be a date such as 2026-12-31"))
    if any(o.title == x.title and o.id != x.id for o in w.entries.values()):
        warn(tr("已有标题相同的记录，请确认是否重复", "a record with the same title exists; check whether this is a duplicate"))
