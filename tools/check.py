"""提交前和提交后使用的检查程序。提交的内容只作为文字读取，不会运行。"""
import importlib.util, re, subprocess, time, unicodedata
import claims, methods, similar
from datetime import datetime, timedelta, timezone
from pathlib import PurePosixPath
from lib import code_lines, account, github_id, archived, CONFIG, ROOT, RESULTS, REASONS, DECIDED, KINDS, ENTRY_PATH, FILE_PATH, TRANSLATION_PATH, STAMPED, Entry, World, attached, hidden_file, hide, language, parse, parse_translation, prose_language, read_files, tr, word

MAX_FILES, MAX_BYTES = 40, 100_000
DAY = 24 * 3600
NOREPLY = re.compile(r"(?:(\d+)\+)?([^@+]+)@users\.noreply\.github\.com", re.I)
MAX_ATTACHED, ATTACHED_BYTES = 1000, CONFIG["files_mb"] * 1_000_000  # 每次提交的附件数量和总大小
GENERATED = re.compile(r"state\.json|people/.+|(?:archive|community)/pages/.+|problems/[a-z0-9-]+/README(\.zh)?\.md|problems/[a-z0-9-]+/pages/.+")
FIELDS = {"by", "by_id", "moved_by_id", "ai", "decided", "at", "from", "uses", "skips", "about", "result", "redid", "coverage", "unchecked", "disagreement", "call", "ongoing", "until", "handover", "check", "sign", "title_en", "title_zh", "lang", "moved_by", "source", "paper", "kind", "pool"}
MAX_COMMITS = 100  # 一条 PR 中的提交数量，每个提交都要检查
CONTROL = re.compile(r"[\x00-\x08\x0e-\x1f\x7f\u202a-\u202e\u2066-\u2069]")  # 影响页面显示的控制字符
RESERVED = re.compile(r"(con|prn|aux|nul|conin\$|conout\$|com\d|lpt\d) *(\..*)?|git~1", re.I)  # Windows 无法保存的名称
CUSTOM_ID = re.compile(r"[a-z0-9][a-z0-9-]{2,40}")  # 课题编号和自定义的记录编号
TOPIC_PARTS = ["背景", "研究目标", "判断标准", "待解决", "资料来源"]  # 新课题必须填写的小节
LINK = re.compile(r"https://[^\s<>()\[\]|\"'`]+")  # 会直接写入页面的链接
SECRETS = [
    (r"gh[pousr]_[A-Za-z0-9]{20,}|github_pat_\w{20,}|\bsk-[A-Za-z0-9_-]{16,}|AKIA[0-9A-Z]{16}|xox[abpr]-\S{10,}|-----BEGIN [A-Z ]*PRIVATE KEY", ("疑似密钥", "what appears to be a secret key")),
    (r"(?:/home/|/Users/|/root/|/tmp/|/mnt/|(?<![A-Za-z])[A-Za-z]:\\)[^\s，。；、）)`]+", ("本机路径", "a local file path")),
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


def landed(ref="HEAD", now=None):
    """最近 24 小时发布的记录：{路径: 发布时间}。时间取自主仓库的合并提交，由 GitHub 写入，与记录中填写的 at 无关。"""
    since, out, when = int(now or time.time()) - DAY, {}, 0
    log = git("log", "--first-parent", "-m", "--min-parents=1", "--no-renames", "--diff-filter=A", "--name-only", "--format=%x00%ct",
              f"--since={datetime.fromtimestamp(since, timezone.utc):%Y-%m-%dT%H:%M:%SZ}", ref, "--", "problems/*/entries/*.md")
    for line in log.split("\n"):
        if line.startswith("\0"):
            when = int(line[1:])
        elif when >= since and ENTRY_PATH.fullmatch(line):
            out.setdefault(line, when)
    return out


def latest_by(w, who, recent):
    """who 最近 24 小时发布的记录，从早到晚：[(时间, 记录)]。recent 为 landed 的结果，新的在前，因此反向读取，使同一秒发布的记录保持先后。
    代为搬入的记录由维护者审核，不计入。"""
    got = [(when, w.entries.get(ENTRY_PATH.fullmatch(path)[2])) for path, when in reversed(recent.items())]
    return sorted(((when, x) for when, x in got if x and x.author == who and not x.get("moved_by")), key=lambda p: p[0])


def quiet(w, recent):
    """新账号短时间内发布大量记录时，暂不发送通知的记录编号。每个账号 24 小时内最多触发 notices_per_day 次通知，见 community.json 的 levels。
    每条记录的次数为它验证和引用的他人记录数，至少计一次。"""
    out = set()
    for who in {w.entries[xid].author for path in recent if (xid := ENTRY_PATH.fullmatch(path)[2]) in w.entries}:
        left = w.limit(who, "notices_per_day")
        for _, x in latest_by(w, who, recent) if left is not None else []:
            left -= max(1, sum(u in w.entries and w.entries[u].author != who for u in {x.get("about"), *x.list("uses")}))
            if left < 0:
                out.add(x.id)
    return out


def quota(w, count, who, recent, size=0):
    """who 再提交 count 条记录和 size 字节的附件时，返回 (24 小时内的条数上限, 可以发布的时间)。上限为 None 表示不限，时间为 0 表示现在就可以。"""
    def wait(used, more, most):
        """used 为已发布的 [(时间, 数量)]。返回再增加 more 而不超过 most 的最早时间。"""
        over, when = sum(n for _, n in used) + more - most, int(time.time())
        if over <= 0:
            return 0
        for when, n in used:
            over -= n
            if over <= 0:
                break
        return when + DAY
    limit, room, mine, late = w.limit(who, "per_day"), w.limit(who, "files_mb_per_day"), latest_by(w, who, recent), 0
    if limit is not None:
        late = wait([(when, 1) for when, _ in mine], count, limit)
    if size and room is not None:
        late = max(late, wait([(when, sum(n for _, n in attached(x))) for when, x in mine], size, room * 1_000_000))
    return limit, late


def loops(w, xid, links):
    """从 xid 出发能否回到自身。引用和验证的对象不能晚于本记录，因此只有时间相同的记录可能形成循环。"""
    todo, seen = [*links(w.entries[xid])], set()
    while todo:
        u = todo.pop()
        if u == xid:
            return True
        if u in w.entries and u not in seen and w.entries[u].at == w.entries[xid].at:
            seen.add(u)
            todo += links(w.entries[u])
    return False


def wrong_account(match, author, author_id):
    if match[1] and author_id:
        return github_id(match[1]) != author_id
    return match[2].lower() != author.lower()


def scope_edit(parent, commit, paths):
    """Filling a missing scope or narrowing a full check requires manual review in its own right."""
    sources = [m for p in paths if (m := ENTRY_PATH.fullmatch(p))]
    if len(sources) != 1:
        return False
    source = sources[0][0]
    topic, xid = sources[0].groups()
    translations = set(paths) - {source}
    if not translations <= {f"problems/{topic}/translations/{xid}.{lang}.md" for lang in ("zh", "en")}:
        return False

    def split(ref, path):
        # Compare the remaining bytes, including comments, ordering and the entire body.
        data = git("cat-file", "blob", f"{ref}:{path}", binary=True)
        if len(data) > MAX_BYTES:
            raise ValueError
        prefix, end, body = re.split(rb"(\r?\n---\r?\n)", data, maxsplit=1)
        head = parse((prefix + end).decode("utf-8"))[0]
        fields = (b"coverage:", b"unchecked:") if path == source else (b"unchecked:",)
        return head, ([line for line in prefix.split(b"\n") if not line.startswith(fields)], end, body)

    try:
        old, before = split(parent, source)
        new, after = split(commit, source)
        allowed = ((None, "full"), (None, "partial"), ("full", "partial"))
        if (before != after or old.get("result") != "holds" or not old.get("about")
                or "unchecked" in old or (old.get("coverage"), new.get("coverage")) not in allowed
                or (new.get("coverage") == "partial") != bool(new.get("unchecked"))):
            return False
        for path in translations:
            old_tr, before = split(parent, path)
            new_tr, after = split(commit, path)
            if before != after or "unchecked" in old_tr or not new_tr.get("unchecked"):
                return False
    except ValueError:
        return False
    return True


def review_edit(mb, commit, parent, mails, can_review, pending):
    """Only flag a follow-up edit for manual review. Git metadata cannot authorize a merge."""
    if not can_review or parent == mb or mails[0] != mails[1]:
        return False
    who = NOREPLY.fullmatch(mails[0])
    if not who or not github_id(who[1]) or not re.fullmatch(r"[a-zA-Z0-9-]{1,39}", who[2]):
        return False
    before = set(git("diff", "--name-only", "--no-renames", "-z", mb, parent).split("\0"))
    diff = git("diff", "--name-status", "--no-renames", "-z", parent, commit).split("\0")[:-1]
    if not diff or any(st != "M" or p not in before or not p.endswith(".md")
                       for st, p in zip(diff[::2], diff[1::2])):
        return False
    return (pending or scope_edit(parent, commit, diff[1::2])) and can_review(who[2], int(who[1]))


def history(mb, head, paths, author, moved, author_id, human, can_review):
    """合并后每个提交都会公开，因此逐个检查作者、删除过的文件和密钥。moved 为 {原作者: 代为搬入的记录编号}。"""
    out, again = [], tr("请运行 python3 tools/hub.py submit，它会将改动合并为一个提交后重新推送", "Run python3 tools/hub.py submit, which combines the changes into one commit and pushes again")
    commits = git("rev-list", f"{mb}..{head}").split()
    pending = bool(human)  # One scope edit cannot authorize unrelated edits in the same history.
    if len(commits) > MAX_COMMITS:
        return [tr(f"包含 {len(commits)} 个提交，上限为 {MAX_COMMITS} 个。{again}", f"The branch contains {len(commits)} commits; the limit is {MAX_COMMITS}. {again}")]
    size = int(git("rev-list", "--disk-usage", "--objects", f"{mb}..{head}"))
    if size > ATTACHED_BYTES + MAX_FILES * MAX_BYTES:
        out.append(tr(f"提交历史合计 {size / 1_000_000:.1f} MB，超过上限，其中可能包含已删除或修改过的文件。{again}", f"The commit history totals {size / 1_000_000:.1f} MB, which exceeds the limit. It may contain files that were later deleted or changed. {again}"))
    for c in commits:
        parents, *mails = git("show", "-s", "--format=%P%n%ae%n%ce", c).split("\n")[:3]
        if len(parents.split()) > 1:
            out.append(tr(f"包含合并提交。{again}", f"The branch contains a merge commit. {again}"))
            continue
        actors = mails[1:] if moved_commit(c, mails, author, moved, author_id) else mails
        if author and any((who := NOREPLY.fullmatch(m)) and wrong_account(who, author, author_id) for m in actors):
            if review_edit(mb, c, parents, mails, can_review, pending):
                human.append(tr(f"提交 {c[:10]} 另有维护者署名，请核对身份和修改内容。",
                                f"Commit {c[:10]} names another maintainer. Review the identity and edits."))
            else:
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


def moved_commit(c, mails, author, moved, author_id):
    """代为搬入的提交：作者是原作者，提交者是搬入的人，且只新增原作者的记录和附件。"""
    who = [NOREPLY.fullmatch(m) for m in mails]
    if not all(who) or not author or wrong_account(who[1], author, author_id):
        return False
    ids = moved.get(account(who[0][2], who[0][1]), set())
    names = [p for p in git("diff-tree", "-r", "--no-commit-id", "--name-only", "-z", c).split("\0") if p]
    return bool(names) and all((m := ENTRY_PATH.fullmatch(p) or FILE_PATH.fullmatch(p) or TRANSLATION_PATH.fullmatch(p)) and m[2] in ids for p in names)


def bad_name(path):
    """附件的文件名是否会妨碍他人使用仓库。返回原因，没有问题则为空。"""
    if len(path) > 180:
        return tr("路径过长，请缩短文件名", "the path is too long; shorten the file name")
    for name in FILE_PATH.fullmatch(path)[3].split("/"):
        if re.search(r'[<>:"\\|?*\x00-\x1f\x7f\ufffd]', name) or name != name.strip(" ").rstrip(".") or RESERVED.fullmatch(name):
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


def check_translations(new, translations, attachments, errors, warns, human=None, old=None):
    """A translation belongs to one new record. It never creates a second submission."""
    known = None
    if human is not None and old is not None:
        known = World({**old, **new}).entries
    for source, text in new.items():
        try:
            x = Entry(source, text)
        except ValueError:
            continue  # entries() reports the source error.
        target = known.get(x.get("about")) if known and x.get("about") else None
        for lang in ("en", "zh"):
            path = f"problems/{x.problem}/translations/{x.id}.{lang}.md"
            if path not in translations:
                if lang != x.source_language and x.get("result") != "withdrawn" and x.get("ai").strip().lower() not in ("", "none", "未使用"):
                    warns.append(at(source, tr(f"AI 助手请随稿补齐标题和全文译文 {path}。手动投稿可只交原文。",
                                               f"AI assistants should include a translated title and full text in {path}. Manual submissions may use the original alone.")))
                continue
            translated = translations[path]
            if CONTROL.search(translated):
                errors.append(at(path, tr("包含看不见的控制字符，请删除", "contains invisible control characters; delete them")))
            for pat, what in SECRETS:
                if re.search(pat, translated):
                    errors.append(at(path, tr(f"译文包含{tr(*what)}，请删除", f"Remove {tr(*what)} from the translation")))
            if re.search(r"【[^】]{0,80}】", translated):
                errors.append(at(path, tr("译文中有未填写的内容", "Fill in all translation placeholders")))
            try:
                fields, title, parts = parse_translation(translated)
            except ValueError as exc:
                errors.append(at(path, str(exc)))
                continue
            if not title or not parts or parts.keys() != x.parts.keys() or any(v and not parts[k] for k, v in x.parts.items()):
                errors.append(at(path, tr("译文需要一级标题和与原文一一对应的完整小节",
                                          "Include a translated # title and all corresponding sections of the original")))
            if fields.keys() - {"redid", "unchecked", "disagreement"} and methods.attachment(x) not in attachments:
                errors.append(at(path, tr("命题和方法的译文须有对应的 claim.json", "Translated claims and methods require a matching claim.json")))
            for field in ("unchecked", "disagreement"):
                if field in fields and not x.get(field):
                    errors.append(at(path, tr(f"原文缺少 {field}，不能在译文新增", f"The source has no {field} to translate")))
                elif x.get(field) and field not in fields:
                    warns.append(at(path, tr(f"请在译文开头补译 {field}", f"Translate {field} above the title")))
            if "redid" in fields and not x.get("redid"):
                errors.append(at(path, tr("原文没有 redid，不能另加验证范围", "The source record has no redid to translate")))
            elif x.get("redid") and "redid" not in fields:
                warns.append(at(path, tr("请在译文开头的两行 --- 之间补译 redid", "Translate redid between --- lines above the title")))
            if human is not None and x.get("coverage") == "full":
                where = limited_scope(title, fields.get("redid", ""), parts, target=target)
                if where:
                    human.append(at(path, scope_conflict(where)))
            if prose_language("\n\n".join(parts.values()), lang) != lang:
                warns.append(at(path, tr("请核对译文语言是否与文件名一致", "Check that the translation language matches the filename")))


def run(base, head=None, author=None, mine=False, *, author_id=None, can_review=None):
    """mine：提交前在本地检查，不检查中间的提交。
    返回 errors（必须修改）、human（需要维护者审核）、late（超过每日条数时，可以发布的时间）、warns（建议）、added（新增记录）、files（附件数量）。"""
    errors, human, warns = [], [], []
    mb, diff = changes(base, head)
    if not diff:
        return dict(errors=[tr("没有检测到改动", "No changes were found")], human=[], late=0, warns=[], added=[], files=0)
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
    new, translations = {}, {}
    # Only an added translation paired with an added source in this diff is a record change.
    # Shared dictionaries and translations of existing records still need maintainer review.
    paired = {f"problems/{m[1]}/translations/{m[2]}.{lang}.md"
              for st, p in diff if st == "A" and (m := ENTRY_PATH.fullmatch(p)) for lang in ("zh", "en")}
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
        elif ENTRY_PATH.fullmatch(path) or (st == "A" and path in paired):
            if (int(git("cat-file", "-s", f"{head}:{path}")) if head else (ROOT / path).stat().st_size) > MAX_BYTES:
                errors.append(at(path, tr(f"文件过大，上限为 {MAX_BYTES // 1000} KB", f"the file is too large; the limit is {MAX_BYTES // 1000} KB")))
                continue
            data = git("cat-file", "blob", f"{head}:{path}", binary=True) if head else (ROOT / path).read_bytes()
            try:
                target = translations if path in paired else new
                target[path] = data.decode("utf-8")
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
            moved.setdefault(account(str(h.get("by")), h.get("by_id")), set()).add(ENTRY_PATH.fullmatch(path)[2])
    e, warned = attachments(sizes, lambda p: git("cat-file", "blob", f"{head}:{p}", binary=True) if head else (ROOT / p).read_bytes(),
                            new, human=human, base=base if head else None)
    errors += e
    if not head:
        for path in git("ls-files", "--others", "--ignored", "--exclude-standard", "-z", "--", "problems/*/files/*").split("\0"):
            if path and "__pycache__" not in path:
                errors.append(at(path, tr("此文件被 Git 的忽略规则排除，不会提交。请改名或删除", "this file is excluded by Git ignore rules and would not be submitted; rename or delete it")))
    old = read_files()
    check_translations(new, translations, sizes, errors, warns, human, old=old)
    e, h, w, added = entries(old, new, author, author_id=author_id)
    human += h
    count, late = len(new) - sum(map(len, moved.values())), 0
    if author and count > 0:
        limit, late = quota(World({p: t for p, t in old.items() if p not in new}), count, account(author, author_id), landed(base), sum(sizes.values()))
        if limit is not None and count > limit:
            errors.append(tr(f"该账号 24 小时内最多自动发布 {limit} 条记录，本次包含 {count} 条，请分批提交", f"This account can publish at most {limit} records in 24 hours; this submission has {count}. Split it into several submissions"))
    if not mine:
        errors += history(mb, head or "HEAD", paths, author, moved, author_id, human, can_review)
    return dict(errors=errors + e, human=human, late=late, warns=warned + warns + w, added=added, files=len(sizes))


def entries(files, new, author, system=(), *, author_id=None):
    """检查新记录的内容。网页提交也使用此函数，system 为程序填写的字段。"""
    errors, human, warns, added = [], [], [], []
    w = World({**files, **new})
    for path, t in new.items():
        say = lambda x: errors.append(at(path, x))
        if CONTROL.search(t):
            say(tr("包含看不见的控制字符，请删除", "contains invisible control characters; delete them"))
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
        check_entry(w, x, say, lambda m: human.append(at(path, m)), lambda m: warns.append(at(path, m)), author, system, author_id)
        for problem, name in w.checks(x.id):
            for m in run_check(problem, name, x):
                say(m)
        added.append(dict(id=x.id, path=path, problem=x.problem))
    for topic in dict.fromkeys(a["problem"] for a in added):
        for xid, (old, share) in similar.find(w, topic, {a["id"] for a in added}).items():
            x = w.entries[xid]
            if similar.words(x) == similar.words(old) and all(x.get(k) == old.get(k) for k in ("from", "about", "result")):
                errors.append(at(x.path, tr(f"内容与 {old.id} 完全相同，请勿重复提交", f"the content is identical to {old.id}; do not submit it twice")))
            else:
                warns.append(at(x.path, similar.note(share, f"{old.name()} [{old.id}]")))
    return errors, human, warns, added


# Limits can concern work outside the target. Ask for review, never assign
# a verdict based on wording.
LIMITED_SCOPE = re.compile(
    r"(?:仅|只)(?:独立)?(?:核对|核验|复核|验证|复算|重做)(?:了)?(?:其中|部分|一部分|第 *[一二三四五六七八九十0-9]+ *[章节项行组])"
    r"|(?:未|没有|未能)(?:独立)?(?:核对|核验|复核|验证|复算|重做|覆盖)(?:其余|其他|全部|剩余|原(?:记录|稿|研究)(?:的|中|关于)|其关于|第 *[一二三四五六七八九十0-9]+ *[章节项行组])"
    r"|(?:原记录|原稿|原研究)第 *[一二三四五六七八九十0-9]+ *[章节项][^。;\n]{0,40}(?:只|仅)(?:做了手算核对|核对了其中|抽查了|复核了部分)"
    r"|(?:只|仅)(?:做了|完成了)?部分(?:核验|验证|复核)"
    r"|(?:未能?|没有|无法)(?:独立|逐项|完整|全部)?(?:检查|重现|复现|验证|核对|复核|复算|覆盖|检验|重算)"
    r"(?:了)?(?:原(?:文|记录|稿|研究|附件)|附件|其余|另外|全部|剩下|剩余|所有|后续|表 *\d|图 *\d|其他|[一二三四五六七八九十0-9]+ *[项行组])"
    r"|(?:其余|剩下|剩余|另外|原稿|原记录|附件中)[^。;\n]{0,50}(?:未|没有)(?:能|独立|全部|逐项)?(?:核对|检查|验证|复核|重算|覆盖|复算|检验)"
    r"|(?:仅|只)(?:检查|核对|复核|验证|复算|重算)了?(?:前|后|一个|单个|[0-9]+ *[项行组])"
    r"|(?:不在|未纳入|排除在)[^。;\n]{0,15}(?:核验|一致|验证|复核|holds)(?:的)?范围"
    r"|\b(?:did not|could not|didn't|unable to|failed to) (?:independently )?(?:verify|check|repeat|review|reproduce|replicate|recompute|test|cover|examine|inspect) "
    r"(?:(?:the|any|all|other|remaining|original|reported|additional) )*(?:appendi(?:x|ces)|attachment|table|figure|section|remainder|case|control|result|claim|experiment|proof)s?\b"
    r"|\b(?:remaining|other|additional) [^.;\n]{0,50}\b(?:unchecked|unverified|not (?:checked|verified|tested))\b"
    r"|\bonly (?:checked|verified|recomputed|repeated) (?:part of|a subset|the first|one of)\b"
    r"|\b(?:did not|could not) (?:check|verify|repeat|recompute) (?:the rest|the remaining|all of)\b", re.I)


UNRUN_PLAN = re.compile(
    r"(?:(?:未构建|未执行|待跑|未实施)的?(?:[“「][^”」\n;。]{1,20}[”」]及)?"
    r" *[a-zA-Z/]{0,24} *(?:计划|草案|方案)"
    r"|(?:计划|草案|方案),?(?:原作者|原记录)?(?:未构建|未执行|待跑|未实施)),?也?$")
UNRUN_DRAFT = re.compile(
    r"(?:(?:未构建|未执行|待跑|未实施|拟议|未运行)(?:的)?[^,;。！？!?\n]{0,20}(?:草案|草稿|契约|计划|方案)"
    r"|Rattle/AnTT[^,;。！？!?\n]{0,12}(?:草案|草稿|契约|等式|引理))", re.I)
CONCRETE_ITEM = re.compile(
    r"表 *\d|图 *\d|式 *\d|第 *[一二三四五六七八九十0-9]+ *[章节项行组]"
    r"|扫描|对照|奇异值|jacobian|table *\d|fig(?:ure|ures|\.)? *\d|eq\.? *\d|section *\d", re.I)
INDEP_PREFIX = re.compile(
    r"(?:未|没有|不)(?:运行|使用|用|调用|依赖|借助|采用|审查|查看|打开|读取|复现)[^,;。！？!?\n]{0,24}$")
TARGET_LIMIT = re.compile(
    r"原(?:稿|记录)(?:在[^,;。:\n]{1,24}(?:中|里))?(?:同样|明确|已|也)?(?:说明|写明|注明)"
    r"(?:(?!本次|此次|本文|复核者)[^我,;。:\n]){0,30}(?:没有|未)(?:检验|验证|检查|复核|复算|重算|核对)")
TARGET_NONCLAIM = re.compile(
    r"原(?:稿|记录)(?:本身|自身)?(?:同样|明确|已|也)?(?:没有|未)(?:判断|涉及|包含|纳入|涵盖|覆盖|检查|核对|验证|复核|复算|重算|检验|讨论)"
    r"|\b(?:the\s+)?original\s+record\s+(?:also\s+)?(?:does|did)\s+not\s+(?:include|cover|check|verify|test|recompute|judge|contain)\b", re.I)
TARGET_REF = re.compile(
    r"原(?:记录|稿|附件)|original\s+(?:record|attachment)", re.I)
EN_PAPER_REFS = re.compile(
    r"^\s+(?:in|of|from)\s+(?:the\s+)?(?:paper(?:'s)?|article(?:'s)?|original\s+paper(?:'s)?)\s+references?\b", re.I)
ZH_CITED_ORIG = re.compile(r"^\s*(?:(?:所)?引用(?:的)?|参考文献)")
PAGE_NUM_OBJ = re.compile(r"^(?:[\sA-Za-z0-9\-/（）()]{0,20}(?:页码|page\s+numbers?))[\s。.;,!?]*$", re.I)
SCOPE_TOKEN = re.compile(
    r"(?:表|table) *(\d+)"
    r"|(?:图|fig(?:ure|ures|\.)?) *(\d+)(?:\s*[–—\-]\s*(\d+))?"
    r"|(?:式|eq\.?) *(\d+)"
    r"|第 *(\d+) *[章节项行组]|section *(\d+)"
    r"|(\d+)\s*%"
    r"|(置信区间|confidence\s+interval)"
    r"|(\bipcc\b)"
    r"|(\bar6\b)"
    r"|(\d+)\s*(?:个|项)?(?:影响)?类别|(\d+)\s*(?:impact\s+)?categor(?:y|ies)", re.I)


def _normalize_scope_text(line):
    # NFKC also turns Chinese semicolons into ASCII semicolons.
    return re.sub(r"[*\x60_]", "", unicodedata.normalize("NFKC", line).replace("’", "'"))


def _span_bounds(text, start, end, seps):
    lo = start
    while lo > 0 and text[lo - 1] not in seps:
        lo -= 1
    hi = end
    while hi < len(text) and text[hi] not in seps:
        hi += 1
    return lo, hi


def _scope_tokens(text):
    tokens = set()
    for m in SCOPE_TOKEN.finditer(text):
        if m.group(1):
            tokens.add(f"table:{int(m.group(1))}")
        elif m.group(2):
            a = int(m.group(2))
            b = int(m.group(3)) if m.group(3) else a
            for k in range(a, min(b, a + 20) + 1):
                tokens.add(f"fig:{k}")
        elif m.group(4):
            tokens.add(f"eq:{int(m.group(4))}")
        elif m.group(5) or m.group(6):
            tokens.add(f"sec:{int(m.group(5) or m.group(6))}")
        elif m.group(7):
            tokens.add(f"pct:{int(m.group(7))}")
        elif m.group(8):
            tokens.add("kw:ci")
        elif m.group(9):
            tokens.add("kw:ipcc")
        elif m.group(10):
            tokens.add("kw:ar6")
        elif m.group(11) or m.group(12):
            tokens.add(f"cat:{int(m.group(11) or m.group(12))}")
    return tokens


def _declared_target_tokens(target, redid=""):
    tokens = set()
    if target is not None:
        sources = [(target.get("unchecked"), target.parts.get("不确定之处", ""))]
        for lang, (_, parts) in (target.other or {}).items():
            sources.append((target.fields.get(lang, {}).get("unchecked", ""), (parts or {}).get("不确定之处", "")))
        for unchecked, uncert in sources:
            lines = [unchecked] if unchecked else []
            lines.extend(line for line, code in code_lines(uncert)[0]
                         if not code and not line.lstrip().startswith(">"))
            for line in lines:
                if line and scope_limit_in_line(line):
                    tokens |= _scope_tokens(_normalize_scope_text(line))
    if redid:
        text = _normalize_scope_text(redid)
        for sent in re.split(r"[。！？!?\n]+", text):
            if TARGET_NONCLAIM.search(sent):
                tokens |= _scope_tokens(sent)
    return tokens


def scope_limit_in_line(line, target_tokens=None, *, in_uncertainties=False):
    text = _normalize_scope_text(line)
    pos = 0
    while True:
        match = LIMITED_SCOPE.search(text, pos)
        if not match:
            return False
        m_text = match[0]
        m_start, m_end = match.start(), match.end()
        pos = m_end
        # If a branch starting with 原稿/原记录/附件中 bled across a comma after an
        # independence verb (e.g. 未运行原记录代码，...，未核对 ...), re-scan after the comma.
        if m_text.startswith(("原稿", "原记录", "附件中")) and "," in m_text:
            s_lo, _ = _span_bounds(text, m_start, m_end, "。；;！？!?\n")
            if INDEP_PREFIX.search(text[s_lo:m_start]):
                pos = m_start + m_text.index(",") + 1
                continue
        # Only exempt an explicitly unexecuted proposal in this clause.
        # Continue looking for omissions in the rest of the same line.
        if (m_text.startswith(("不在", "未纳入", "排除在"))
                and UNRUN_PLAN.search(text, max(0, m_start - 64), m_start)):
            continue
        # A statement about what the target did not do is not itself a
        # limitation of the verification. Never cross into the next clause.
        if TARGET_LIMIT.fullmatch(m_text):
            continue
        c_lo, c_hi = _span_bounds(text, m_start, m_end, ",;。！？!?\n")
        clause = text[c_lo:c_hi]
        s_lo, s_hi = _span_bounds(text, m_start, m_end, "。！？!?\n")
        sentence = text[s_lo:s_hi]
        # Exempt unbuilt/unexecuted drafts or contracts when no other concrete item is listed.
        if UNRUN_DRAFT.search(clause) and not CONCRETE_ITEM.search(clause):
            continue
        # Exempt references only to secondary citations or bibliographic page numbers.
        if m_text.endswith("原文") and ZH_CITED_ORIG.search(text[m_end:]):
            continue
        if EN_PAPER_REFS.search(text[m_end:c_hi]):
            continue
        if PAGE_NUM_OBJ.match(text[m_end:c_hi]):
            continue
        # Exempt when the same sentence explicitly states the target itself omitted/did not judge it.
        if TARGET_NONCLAIM.search(sentence):
            continue
        # In Uncertainties, exempt restatements of concrete boundaries already declared by the target.
        if in_uncertainties and target_tokens and not TARGET_REF.search(clause):
            c_tokens = _scope_tokens(clause)
            if c_tokens and c_tokens <= target_tokens:
                continue
        return True


def limited_scope(title, redid, parts, target=None):
    """Locate the first lead without quoting untrusted Markdown in a public comment."""
    if scope_limit_in_line(title):
        return tr("标题", "title")
    if scope_limit_in_line(redid):
        return "redid"
    target_tokens = _declared_target_tokens(target, redid)
    for section, en in (("研究过程", "Method"), ("依据", "Evidence"), ("不确定之处", "Uncertainties")):
        in_uncert = (section == "不确定之处")
        for i, (line, code) in enumerate(code_lines(parts.get(section, ""))[0], 1):
            if (not code and not line.lstrip().startswith(">")
                    and scope_limit_in_line(line, target_tokens, in_uncertainties=in_uncert)):
                return tr(f"“{section}”第 {i} 行", f"{en}, line {i}")


def scope_conflict(where):
    return tr(f"填写了 full，但 {where} 提到范围限制。请对照直接对象的分项结果和附件，若有遗漏请改用 partial 并列出未核内容",
              f"Full coverage was selected but a limit is mentioned in {where}. Compare the target's findings and attachments. For omissions use partial and list unchecked items")


def check_verification(x, old, say, human):
    """Only new records pass through this gate. Older sources retain their reported fields."""
    result, coverage = x.get("result"), x.get("coverage")
    if not old or not old.claim or result not in ("holds", "partly", "fails", "inconclusive"):
        if any(x.get(k) for k in ("coverage", "unchecked", "disagreement")):
            say(tr("只有验证研究结果时才填写 coverage、unchecked 和 disagreement",
                   "Use coverage, unchecked and disagreement only to verify a research result"))
        if old and not old.claim and result in ("partly", "fails", "inconclusive"):
            say(tr("未完成解答请提交后续研究，不能把问题标为有分歧",
                   "Submit unfinished work on a question as follow-up research"))
        return
    if coverage == "full":
        where = limited_scope(x.title, x.get("redid"), x.parts, target=old)
        if where:
            human(scope_conflict(where))
    for k in ("about", "result", "redid", "coverage", "unchecked", "disagreement"):
        if isinstance(x.head.get(k), list):
            say(tr(f"{k} 应为单行文字", f"{k} must be plain text on one line"))
    if coverage not in ("full", "partial", "none"):
        say(tr("验证须填写 coverage: full（完整）、partial（部分）或 none（未能核验）。"
               "旧版模板请在原稿 redid 下补填。只核验部分且相符时保留 holds，填 partial 并在 unchecked 列出未核内容",
               "Set coverage to full, partial or none. For older templates add it below redid in the original. "
               "If the items checked agree but others remain, keep holds, use partial and list the omissions in unchecked"))
    elif (coverage == "none") != (result == "inconclusive"):
        say(tr("未能核验请同时填写 coverage: none 和 result: inconclusive",
               "Use coverage: none and result: inconclusive together when no comparison was possible"))
    unchecked = x.get("unchecked").strip().rstrip("。.!！").casefold()
    if coverage in ("partial", "none") and (len(unchecked) < 4 or unchecked in {
            "none", "nothing", "not applicable", "全部核验完毕", "无未核内容", "已全部核验", "没有未核内容"}):
        say(tr("请在 unchecked 说明哪些内容未核验", "Describe what remains unchecked in unchecked"))
    if coverage == "full" and x.get("unchecked"):
        say(tr("填写了 unchecked 时不能选择 full", "Full coverage cannot have unchecked items"))
    if result in ("partly", "fails"):
        # Reject empty or explicitly non-answers. The evidence itself needs human review.
        difference = x.get("disagreement").strip().rstrip("。.!！").casefold()
        if (len(difference) < 6 or difference == unchecked
                or difference in {"未发现任何差异", "没有发现差异", "没有发现错误", "没有发现不一致", "未能完成全部验证",
                                  "no differences", "no discrepancy", "no discrepancy found", "not checked", "not verified",
                                  "no differences found", "unable to verify", "insufficient time", "not enough time",
                                  "没有发现任何差异", "没有发现任何错误", "没有足够的时间", "无法完成核验", "无法完成验证"}):
            say(tr("请在 disagreement 写出原结论和复核中发现的具体差异。只核验一部分且相符请用 holds 和 partial",
                   "Give the claim and the observed difference in disagreement. Use holds and partial if the checked items agree"))
    elif x.get("disagreement"):
        say(tr("填写 disagreement 时请使用 partly 或 fails", "Use partly or fails when supplying disagreement"))


def check_entry(w, x, say, human, warn, author, system, author_id):
    if RESERVED.fullmatch(x.id):
        say(tr("这个编号在 Windows 上无法保存，请更换", "this ID cannot be stored on Windows; choose another one"))
    if "lang" in x.head and x.head["lang"] not in ("zh", "en"):
        say(tr("lang 只能填写 zh 或 en", "lang must be zh or en"))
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
    for key in ("by_id", "moved_by_id"):
        if key in x.head and not github_id(x.head[key]):
            say(tr(f"{key} 必须是 GitHub 数字账号 ID", f"{key} must be a numeric GitHub account ID"))
    if "moved_by_id" in x.head and not x.get("moved_by"):
        say(tr("moved_by_id 需要同时填写 moved_by", "moved_by_id requires moved_by"))
    # Only the PR or issue author supplied by GitHub can authorize a submission.
    # A legacy login may identify an old record, but cannot authenticate its owner.
    if author_id is not None:
        key = "moved_by_id" if x.get("moved_by") else "by_id"
        submitter = x.mover if x.get("moved_by") else x.author
        if not github_id(author_id) or submitter != f"id:{author_id}":
            say(tr(f"提交者的 GitHub 数字 ID 不匹配或缺失，请核实并填写 {key}: {author_id}",
                   f"Missing or mismatched GitHub account ID. Verify and set {key}: {author_id}"))
        if x.get("moved_by") and not x.by_id:
            say(tr("请核实并填写原作者的 by_id", "Verify and supply the original author's by_id"))
        if any(not re.fullmatch(r"id:[1-9][0-9]{0,18}", name) for name in x.list("handover")):
            say(tr("handover 请使用 [id:数字] 指定账号", "Use [id:NUMBER] for handover"))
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
    if not x.get("ai"):
        say(tr("ai 应填写所用模型的名称和版本；未使用 AI 时填写“未使用”", "ai must be the name and version of the model used, or “none” if no AI was used"))
    if x.get("decided") not in DECIDED:
        say(tr("decided 只能是 human（用户指定方向）或 ai（AI 自行选择）", "decided must be human (the user chose the direction) or ai (the AI chose it)"))
    # 内容
    if not x.title:
        say(tr("缺少标题。请用一行“# 结论”概括内容", "the title is missing; summarize the content in one line starting with “# ”"))
    if not x.get("lang") and x.source_language != language(x.title):
        warn(tr("标题与正文的语言可能不同。可用 lang: zh 或 lang: en 标明正文语言。",
                "The title and body may use different languages. Set lang: zh or lang: en to identify the body language."))
    limit, better = (120, 45) if language(x.title) == "zh" else (240, 150)
    if len(x.title) > limit:
        say(tr(f"标题过长（{len(x.title)} 字），上限为 {limit} 字", f"the title is too long ({len(x.title)} characters); the limit is {limit}"))
    elif len(x.title) > better:
        warn(tr(f"标题较长（{len(x.title)} 字），建议不超过 {better} 字，细节写入正文", f"the title is long ({len(x.title)} characters); keep it under {better} and move details to the text"))
    for name, text in [("标题", x.title), *x.parts.items(), *[(k, x.get(k)) for k in x.head]]:
        m = re.search(r"【[^】]{0,80}】", text)
        if m:
            say(tr(f"“{name}”中有未填写的内容：{m[0]}", f"“{word(name)}” contains a placeholder that was not filled in: {m[0]}"))
    old, top = w.entries.get(x.get("about")), w.entries.get(x.problem)
    asks = x.get("result") == "replaces" and old and not old.claim  # 问题的更新版本仍然可以是问题
    if x.notice:
        need, why = ["撤回原因"], ("", "")
    elif x is top and not x.get("pool"):
        need, why = TOPIC_PARTS, ("。新课题的要求见 problems/README.zh.md", "; problems/README.md describes the requirements for topics")
    elif x.claim or x.get("about") and not asks or "依据" in x.parts:
        need, why = ["研究过程", "依据", "不确定之处"], ("", "")
    else:
        need, why = ["待解决"], ("。提出问题时需要说明待解决的内容", "; a question must state what is to be solved")
    for s in need:
        if len(x.parts.get(s, "")) < 4:
            say(tr(f"“{s}”未填写或内容过短{why[0]}", f"“{word(s)}” is missing or too short{why[1]}"))
    # 上级记录
    up = x.get("from")
    if not up:
        if x.id != x.problem:
            say(tr("from 未填写。除课题本身外，每条记录都需要指定上级记录", "from is empty; every record except the topic itself needs a parent record"))
        elif not x.get("pool"):  # 题库由维护者审核
            check_topic(w, x, say)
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
    if top and top.gone and x is not top and not x.notice:
        say(tr(f"课题 {top.id} 已隐藏或撤回，不再接受新记录", f"the topic {top.id} was hidden or withdrawn and no longer accepts records"))
    for k in dict.fromkeys([up, x.get("about"), *x.list("uses")]):
        e = w.entries.get(k)
        if e and e.hidden:
            say(tr(f"{k} 已由维护者隐藏，不能引用、验证或继续研究", f"{k} was hidden by a maintainer and cannot be cited, verified or extended"))
        elif e and e.notice and not x.notice:
            say(tr(f"{k} 是撤回说明，不能引用、验证或继续研究", f"{k} is a withdrawal notice and cannot be cited, verified or extended"))
        elif e and e.withdrawn and not x.notice:
            warn(tr(f"{k} 已由作者撤回，请确认是否仍需引用、验证或继续研究", f"{k} was withdrawn by its author; check whether you still need to cite, verify or extend it"))
    # 引用
    if len(x.list("uses")) != len(set(x.list("uses"))):
        say(tr("uses 中有重复编号，请每条依据只列一次", "List each record ID only once in uses"))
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
    if loops(w, x.id, lambda e: e.list("uses")):
        say(tr("uses 形成了循环", "uses forms a loop"))
    if top and up == x.problem and not x.get("about") and not top.get("pool"):
        candidates = [u for u in w.deps(x.id) if (e := w.entries.get(u)) and e.problem == up
                      and e.id != x.id and e.claim and e.gap and not e.gone and e.at <= x.at
                      and w.latest(u) == u and x.id not in w.chain(u)]
        if candidates:
            ids = ", ".join(candidates[:3])
            warn(tr(f"若直接推进 {ids} 中某项成果的“待解决”，请阅读该记录并考虑将 from 指向它。独立探索可保留课题为上级。uses 仍按实际依据填写。",
                    f"If you pursue an open problem in one of these results ({ids}), read it and consider using its ID in from. Keep the topic for independent work. List actual dependencies in uses either way."))
    # 验证
    a, res = x.get("about"), x.get("result")
    check_verification(x, old, say, human)
    if bool(a) != bool(res):
        say(tr("about 和 result 必须同时填写，或同时留空", "about and result must both be filled in or both be empty"))
    elif a:
        if a not in w.entries or a == x.id:
            say(tr("about 应填写被验证记录的编号", "about must be the ID of the record being verified"))
        elif w.entries[a].at > x.at:
            say(tr("about 指定的记录晚于本记录", "the record given in about is later than this record"))
        elif loops(w, x.id, lambda e: e.list("about")):
            say(tr("about 形成了循环", "about forms a loop"))
        elif res not in RESULTS:
            say(tr("result 只能是 holds（一致）、fails（不一致）、partly（有具体分歧）、inconclusive（无法判定）、replaces（作者更新）或 withdrawn（作者撤回）", "result must be holds (agrees), fails (disagrees), partly (mixed findings), inconclusive (unable to assess), replaces (updated by the author) or withdrawn (withdrawn by the author)"))
        elif res == "replaces" and not w.may_replace(a, x.author):
            say(tr("replaces 只能由原作者或 handover 中指定的账号使用。其他情况请使用 fails，或提交后续研究", "replaces may only be used by the original author or an account listed in handover; otherwise use fails or submit follow-up research"))
        elif res == "withdrawn":
            if not w.may_replace(a, x.author):
                say(tr("只能撤回自己的记录", "only the author can withdraw a record"))
            elif old.problem != x.problem:
                say(tr("撤回说明需要与原记录属于同一课题", "a withdrawal notice must be in the same topic as the record"))
            elif any(e.notice and e.get("about") == a and e is not x and not e.withdrawn for e in w.entries.values()):
                say(tr(f"{a} 已经撤回", f"{a} is already withdrawn"))
            elif old is top and w.guests.get(old.id):
                say(tr("已有其他账号在该课题中发布记录，不能撤回课题", "other accounts have published records in this topic, so it cannot be withdrawn"))
        elif res != "replaces":
            if len(x.get("redid")) < 6:
                say(tr("redid 应说明实际验证的范围", "redid must state what was actually verified"))
            if res == "holds" and w.entries[a].claim and w.entries[a].author == x.author:
                warn(tr("这是对自己结果的验证，可以提交，但不计为他人验证", "this verifies your own result; it can be submitted but does not count as verification by others"))
            elif res == "holds" and old.claim and not w.may_confirm(old, x.author):
                warn(tr("原作者对赞同自己结果的核验作出相符回评，不计入状态和账号等级",
                        "An author's endorsement of a check agreeing with their own work does not count toward status or levels"))
            if res == "holds" and w.entries[a].ongoing:
                warn(tr(f"{a} 是长期问题，不会自动标为已解决。提交进展请使用 --from {a}", f"{a} is a long-term question and is not marked as solved automatically; to submit progress, use --from {a}"))
    if x.get("ongoing") and (x.get("ongoing") != "yes" or x.claim):
        say(tr("ongoing 只能用于问题，值为 yes", "ongoing may only be used for questions, with the value yes"))
    if x.get("until") and not re.fullmatch(r"\d{4}-\d{2}-\d{2}", x.get("until")):
        say(tr("until 的日期格式为 2026-12-31", "until must be a date such as 2026-12-31"))
    if not x.notice and any(o.title == x.title and o.id not in (x.id, x.get("about")) for o in w.entries.values()):
        warn(tr("已有标题相同的记录，请确认是否重复", "a record with the same title exists; check whether this is a duplicate"))


def topic_id():
    return tr("课题编号应为 3 至 41 个小写英文字母、数字或连字符，例如 bird-songs", "a topic ID must consist of 3 to 41 lowercase letters, digits or hyphens, for example bird-songs")


def check_topic(w, x, say):
    """新课题通过检查后立即开放，先显示在孵化区。"""
    if not CUSTOM_ID.fullmatch(x.id):
        say(topic_id())
    if x.claim or x.get("about"):
        say(tr("课题说明中不能包含研究结果，请在课题中另行提交", "a topic description cannot contain results; submit them as separate records in the topic"))
    if not LINK.search(x.parts.get("资料来源", "")):
        say(tr("“资料来源”需要包含公开资料的链接，以 https:// 开头", "“Sources” must contain a link to public material that starts with https://"))
    limit = w.limit(x.author, "topics")
    if limit is not None and len(w.nursed(x.author)) > limit:
        say(tr(f"该账号在孵化区的课题已达上限（{limit} 个）。已有课题显示在首页或撤回后，可以再开设新课题", f"This account has reached its limit of {limit} topics in the incubator. It can open another once one of them is listed on the home page or withdrawn"))
