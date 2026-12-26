"""将网页提交的表单转换为研究记录，使用与 PR 相同的检查，通过后写入 main。

表单内容只作为文字处理，不会运行。作者固定为提交表单的 GitHub 账号。
"""
import json, os, re, subprocess, sys
from http.client import HTTPException
from pathlib import PurePosixPath
from urllib.parse import quote, unquote
from urllib.request import Request, urlopen
from common import REPO, ROOT, api, bullets, notify, say, url
import check as checker
import claims
from page_parts import safe
from lib import IMAGES, World, code_lines, read_files, tr, use, word, world

# 表单有中文和英文两种，栏目和选项的名称与 .github/ISSUE_TEMPLATE 中的文件一致
LABELS = {"zh": {"相关记录编号": "target", "提交类型": "how", "结论": "title", "研究过程": "did", "依据": "proof", "不确定之处": "unsure", "待解决": "gap", "使用的 AI": "ai", "问题": "title", "问题说明": "gap"},
          "en": {"Record ID": "target", "Type of submission": "how", "Conclusion": "title", "Method": "did", "Evidence": "proof", "Uncertainties": "unsure", "Open problems": "gap", "AI used": "ai", "Question": "title", "Details": "gap"}}
HOW = {"后续研究的结果": "", "验证：结果一致": "holds", "验证：结果不一致": "fails", "验证：部分一致": "partly", "解决了该问题": "solved", "未得到结论的尝试": "inconclusive",
       "Result of follow-up research": "", "Verification: results agree": "holds", "Verification: results disagree": "fails", "Verification: results partly agree": "partly", "Problem solved": "solved", "Inconclusive attempt": "inconclusive"}


def read_form(body, title=""):
    """正式投稿首行是记录编号栏目。求助中即使贴了完整表单也跳过。"""
    lines = body.replace("\r\n", "\n").split("\n")
    lang = {"### Record ID": "en", "### 相关记录编号": "zh"}.get(lines[0])
    if not lang or title.lstrip().lower().startswith("[help]"):
        return {}
    fields = LABELS[use(lang)]
    got, now = {}, None
    for line in lines:
        name = line[4:].strip() if line.startswith("### ") else None
        if name in fields and fields[name] not in got:
            now = fields[name]
            got[now] = []
        elif now:
            got[now].append(line)
    return {k: "" if (t := "\n".join(v).strip()) == "_No response_" else t for k, v in got.items()}


def one(text, n=200):
    """用于字段的单行内容：只取第一行，并去掉特殊符号。"""
    return re.sub(r"[\[\]#]", "", " ".join(text.strip().split("\n")[0].split()))[:n]


def para(text):
    """用于正文的内容：转义小标题，去掉注释，闭合未结束的代码块。代码中的 # 保持不变。"""
    lines, end = code_lines(re.sub(r"<!--|-->", "", text))
    lines = [line if code else re.sub(r"^(\s{0,3})(#+)", lambda m: m[1] + "＃" * len(m[2]), line) for line, code in lines]
    return "\n".join(lines + ([end] if end else [])).strip()


def to_entry(form, issue, w):
    """返回 (路径, 内容, 错误)。"""
    target = one(form.get("target", "")).strip("`")
    if target not in w.entries:
        return "", "", [tr(f"“相关记录编号”中的“{target}”不存在。编号显示在记录页面的“参与”一节，也是页面网址的最后一段", f"The record “{target}” given in “Record ID” does not exist. The ID is shown under “Participate” on the page of the record, and is the last part of its address")]
    question = "how" not in form
    if not question and form["how"] not in HOW:
        return "", "", [tr("“提交类型”需要从选项中选择", "Choose one of the options for “Type of submission”")]
    if not question and not form.get("proof"):
        return "", "", [tr("“依据”未填写。如果还没有研究结果，请使用“提出问题”表单", "“Evidence” is empty. If there is no result yet, use the form “Ask a question”")]
    x = w.entries[w.latest(target)]
    how = "" if question else HOW[form["how"]]
    inconclusive = how == "inconclusive"
    if inconclusive:
        how = ""
    if how == "solved" and x.claim:
        return "", "", [tr("所选记录是研究结果，不是问题。请将“提交类型”改为“验证”或“后续研究的结果”", "The record is a result, not a question. Change “Type of submission” to one of the verifications or to “Result of follow-up research”")]
    if how in ("holds", "fails", "partly") and not x.claim:
        return "", "", [tr("所选记录是问题，不是研究结果。请将“提交类型”改为“解决了该问题”或“后续研究的结果”", "The record is a question, not a result. Change “Type of submission” to “Problem solved” or “Result of follow-up research”")]
    how = "holds" if how == "solved" else how
    up, uses = w.place(x.id, "about" if how else "from")
    login = issue["user"]["login"]
    at = re.sub(r"[-:]", "", issue["created_at"])[:15].replace("T", "-")
    xid = f"{at}-{login.lower()}-{issue['number'] % 65536:04x}"
    head = [("by", login), ("ai", one(form.get("ai", "")) or tr("未说明", "not stated")), ("decided", "human"), ("at", at), ("from", up), ("uses", f"[{', '.join(uses)}]")]
    if inconclusive:
        head.append(("kind", "未得到结论"))
    if how:
        head += [("about", x.id), ("result", how), ("redid", tr("见“研究过程”", "see “Method”"))]
    if question:
        head.append(("call", "yes"))
    if x.get("sign"):
        head.append(("sign", one(x.get("sign"), 20)))
    head.append(("issue", issue["number"]))
    parts = [("待解决", form.get("gap", ""))] if question else [("研究过程", form.get("did", "")), ("依据", form["proof"]), ("不确定之处", form.get("unsure") or tr("提交者未填写。", "Not filled in by the submitter.")), ("待解决", form.get("gap", ""))]
    text = "---\n" + "".join(f"{k}: {v}".rstrip() + "\n" for k, v in head) + f"---\n\n# {re.sub(r'^#+ *', '', ' '.join(form.get('title', '').split(chr(10))[0].split()))}\n"
    text += "".join(f"\n## {word(k)}\n{para(v)}\n" for k, v in parts if v.strip())
    return f"problems/{x.problem}/entries/{xid}.md", text, []


# 拖入文本框的文件由 GitHub 保存，表单中只有链接。图片链接有 Markdown 和 HTML 两种写法
UPLOAD = r"https://github\.com/user-attachments/(?:assets/[0-9a-f-]{36}|files/\d+/[^\s()<>\[\]\"']+)"
UPLOADED = re.compile(rf"""<img\b[^<>]*?\bsrc="(?P<a>{UPLOAD})"[^<>]*>|!?\[(?P<label>[^\[\]\n]*)\]\((?P<b>{UPLOAD})\)|(?P<c>{UPLOAD})""")
SUFFIX = {"image/png": ".png", "image/jpeg": ".jpg", "image/gif": ".gif", "image/webp": ".webp", "image/svg+xml": ".svg", "video/mp4": ".mp4", "video/quicktime": ".mov"}


def download(url):
    """返回 (内容, 类型)。最多读取到附件的上限。"""
    with urlopen(Request(url, headers={"User-Agent": "OpenSciLang"}), timeout=60) as r:
        return r.read(checker.ATTACHED_BYTES + 1), r.headers.get_content_type()


def cite_method(head, data):
    """只补入格式有效的方法引用。解析错误、方法是否可用和算例签名由附件检查处理。"""
    try:
        ref = claims.loads(data).get("method", {}).get("ref")
    except ValueError:
        return head
    if not ref:
        return head

    def merge(m):
        uses = [x.strip() for x in m[1].split(",") if x.strip()]
        return f"uses: [{', '.join(dict.fromkeys([*uses, ref]))}]"

    return re.sub(r"(?m)^uses: \[([^\]\n]*)\]$", merge, head, count=1)


def take_files(path, text, got, fetch=download):
    """将表单中上传的文件保存为记录的附件，并把链接改为仓库内的位置。got 保存已下载的内容。返回 (正文, {路径: 内容}, 错误)。"""
    xid, folder = PurePosixPath(path).stem, path.replace("/entries/", "/files/")[:-3]
    names, files = {}, {}
    head, text = text.split("\n---\n", 1)  # 字段中的链接不处理
    head += "\n---\n"
    for m in UPLOADED.finditer(text):
        url = m["a"] or m["b"] or m["c"]
        if url in names:
            continue
        if sum(map(len, files.values())) > checker.ATTACHED_BYTES:
            break  # 已超过上限，由后续检查说明
        try:
            data, kind = got[url] = got.get(url) or fetch(url)
        except (OSError, HTTPException):
            return head + text, {}, [tr(f"附件 {url} 下载失败。请稍后编辑此 Issue 并保存，以重新检查；仍然失败时请重新上传文件", f"The attachment {url} could not be downloaded. Edit and save this issue later to run the check again. If it still fails, upload the file again")]
        tail = unquote(url.rsplit("/", 1)[1])
        if "/assets/" in url:
            name = f"file-{len(names) + 1}{SUFFIX.get(kind, '.bin')}"
        else:  # GitHub 会改动网址中的文件名，优先使用链接文字中的原名
            label = (m["label"] or "").strip()
            same = PurePosixPath(label).suffix.lower() == PurePosixPath(tail).suffix.lower() != ""
            name = re.sub(r"[\s\\/:*?\"<>|\x00-\x1f]+", "-", label if same else tail).strip("-. ")[-60:].lstrip("-. ")
            if not name or checker.bad_name(f"{folder}/{name}"):
                name = f"file-{len(names) + 1}{PurePosixPath(name).suffix}"
        stem, end, used, k = PurePosixPath(name).stem, PurePosixPath(name).suffix, [n.casefold() for n in names.values()], 2
        while name.casefold() in used:
            name, k = f"{stem}-{k}{end}", k + 1
        names[url] = name
        files[f"{folder}/{name}"] = data

    claim = f"{folder}/claim.json"
    if claim in files:
        head = cite_method(head, files[claim])

    def swap(m):
        name = names.get(m["a"] or m["b"] or m["c"])
        if not name:
            return m[0]
        return f"{'!' if PurePosixPath(name).suffix.lower() in IMAGES else ''}[{name}](../files/{xid}/{quote(name)})"
    return head + UPLOADED.sub(swap, text), files, []


def check_form(files, path, text, uploads, login):
    """记录和附件使用同一份表单内容，共同收集需要人工审核的事项。"""
    records = {path: text}
    errors, human, _, added = checker.entries(files, records, login, ("issue",))
    errors += checker.attachments({p: len(d) for p, d in uploads.items()}, uploads.get, records, human=human)[0]
    errors = [e.replace(checker.at(path, ""), "") for e in errors]
    human = [e.replace(checker.at(path, ""), "") for e in human]
    return errors, human, added


def git(*a):
    return subprocess.run(["git", *a], cwd=ROOT, check=True, capture_output=True, text=True).stdout


def main():
    event = json.load(open(os.environ["GITHUB_EVENT_PATH"], encoding="utf-8"))
    issue, n = event["issue"], event["issue"]["number"]
    form = read_form(issue.get("body") or "", issue["title"])
    if "target" not in form or "title" not in form:
        return print("不是研究记录表单，跳过")
    if event["sender"]["login"] != issue["user"]["login"] or issue["user"]["type"] != "User":
        return print("只处理提交者本人的填写和修改")
    got = {}
    for _ in range(3):
        git("fetch", "-q", "origin", "main")
        git("reset", "-q", "--hard", "origin/main")
        files = read_files()
        w = World(files)
        if any(x.get("issue") == str(n) for x in w.entries.values()):
            return print("该表单已处理")
        path, text, errors = to_entry(form, issue, w)
        human, uploads = [], {}
        if not errors:
            text, uploads, errors = take_files(path, text, got)
        if not errors:
            errors, human, added = check_form(files, path, text, uploads, issue["user"]["login"])
        if errors:
            say(n, tr(f"**检查未通过。请编辑此 Issue 并修改以下内容，保存后会自动重新检查：**\n\n{bullets(errors)}", f"**The check failed. Edit this issue to fix the following. It is checked again when you save:**\n\n{bullets(errors)}"))
            sys.exit(1)
        if human:
            return say(n, tr(f"**检查未发现错误，以下情况需要维护者审核：**\n\n{bullets(human)}", f"**The check found no errors. The following requires review by a maintainer:**\n\n{bullets(human)}"))
        (ROOT / path).write_text(text, encoding="utf-8")
        for p, data in uploads.items():
            (ROOT / p).parent.mkdir(parents=True, exist_ok=True)
            (ROOT / p).write_bytes(data)
        git("add", "-f", "--", path, *uploads)
        u = issue["user"]
        title = safe(world().entries[added[0]["id"]].title, 100)
        git("commit", "-q", f"--author={u['login']} <{u['id']}+{u['login']}@users.noreply.github.com>", "-m", f"{title} (#{n})")
        if subprocess.run(["git", "push", "-q", "origin", "HEAD:main"], cwd=ROOT).returncode == 0:
            break
    else:
        raise RuntimeError("推送失败，已重试三次")
    x = world().entries[added[0]["id"]]
    say(n, tr(f"已发布：[{safe(x.title)}]({url(x)})。页面将在几分钟内生成。该记录被引用或验证时，会在此处通知。", f"Published: [{safe(x.title, 240)}]({url(x)}). The page will be generated within a few minutes. You will be notified here when the record is cited or verified."))
    api(f"repos/{REPO}/issues/{n}", "PATCH", state="closed", state_reason="completed")
    notify(added, n)


if __name__ == "__main__":
    main()
