"""将网页提交的表单转换为研究记录，使用与 PR 相同的检查，通过后写入 main。

表单内容只作为文字处理，不会运行。作者固定为提交表单的 GitHub 账号。
"""
import json, os, re, subprocess, sys
from common import REPO, ROOT, api, bullets, notify, say, url
import check as checker
from build import safe
from lib import World, code_lines, read_files, world

FIELDS = {"相关记录编号": "target", "提交类型": "how", "结论": "title", "研究过程": "did", "依据": "proof", "不确定之处": "unsure", "待解决": "gap", "使用的 AI": "ai",
          "问题": "title", "问题说明": "gap"}
HOW = {"后续研究的结果": "", "验证：结果一致": "holds", "验证：结果不一致": "fails", "验证：部分一致": "partly", "解决了该问题": "holds"}


def read_form(body):
    """表单内容的格式为“### 栏目名”加正文。同名栏目只取第一个。"""
    got, now = {}, None
    for line in body.replace("\r\n", "\n").split("\n"):
        name = line[4:].strip() if line.startswith("### ") else None
        if name in FIELDS and FIELDS[name] not in got:
            now = FIELDS[name]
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
        return "", "", [f"“相关记录编号”中的“{target}”不存在。编号显示在记录页面的“参与”一节，也是页面网址的最后一段"]
    question = "how" not in form
    if not question and form["how"] not in HOW:
        return "", "", ["“提交类型”需要从选项中选择"]
    if not question and not form.get("proof"):
        return "", "", ["“依据”未填写。如果还没有研究结果，请使用“提出问题”表单"]
    x = w.entries[w.latest(target)]
    how = "" if question else HOW[form["how"]]
    if form.get("how") == "解决了该问题" and x.claim:
        return "", "", ["所选记录是研究结果，不是问题。请将“提交类型”改为“验证”或“后续研究的结果”"]
    if form.get("how", "").startswith("验证") and not x.claim:
        return "", "", ["所选记录是问题，不是研究结果。请将“提交类型”改为“解决了该问题”或“后续研究的结果”"]
    up, uses = w.place(x.id, "about" if how else "from")
    login = issue["user"]["login"]
    at = re.sub(r"[-:]", "", issue["created_at"])[:15].replace("T", "-")
    xid = f"{at}-{login.lower()}-{issue['number'] % 65536:04x}"
    head = [("by", login), ("ai", one(form.get("ai", "")) or "未说明"), ("decided", "human"), ("at", at), ("from", up), ("uses", f"[{', '.join(uses)}]")]
    if how:
        head += [("about", x.id), ("result", how), ("redid", "见“研究过程”")]
    if question:
        head.append(("call", "yes"))
    if x.get("sign"):
        head.append(("sign", one(x.get("sign"), 20)))
    head.append(("issue", issue["number"]))
    parts = [("待解决", form.get("gap", ""))] if question else [("研究过程", form.get("did", "")), ("依据", form["proof"]), ("不确定之处", form.get("unsure") or "提交者未填写。"), ("待解决", form.get("gap", ""))]
    text = "---\n" + "".join(f"{k}: {v}".rstrip() + "\n" for k, v in head) + f"---\n\n# {re.sub(r'^#+ *', '', ' '.join(form.get('title', '').split(chr(10))[0].split()))}\n"
    text += "".join(f"\n## {k}\n{para(v)}\n" for k, v in parts if v.strip())
    return f"problems/{x.problem}/entries/{xid}.md", text, []


def git(*a):
    return subprocess.run(["git", *a], cwd=ROOT, check=True, capture_output=True, text=True).stdout


def main():
    event = json.load(open(os.environ["GITHUB_EVENT_PATH"], encoding="utf-8"))
    issue, n = event["issue"], event["issue"]["number"]
    form = read_form(issue.get("body") or "")
    if "target" not in form or "title" not in form:
        return print("不是研究记录表单，跳过")
    if event["sender"]["login"] != issue["user"]["login"] or issue["user"]["type"] != "User":
        return print("只处理提交者本人的填写和修改")
    for _ in range(3):
        git("fetch", "-q", "origin", "main")
        git("reset", "-q", "--hard", "origin/main")
        files = read_files()
        w = World(files)
        if any(x.get("issue") == str(n) for x in w.entries.values()):
            return print("该表单已处理")
        path, text, errors = to_entry(form, issue, w)
        human = []
        if not errors:
            errors, human, _, added = checker.entries(files, {path: text}, issue["user"]["login"], ("issue",))
            errors = [e.replace(f"{path}：", "") for e in errors]
            human = [e.replace(f"{path}：", "") for e in human]
        if errors:
            say(n, f"**检查未通过。请编辑此 Issue 并修改以下内容，保存后会自动重新检查：**\n\n{bullets(errors)}")
            sys.exit(1)
        if human:
            return say(n, f"**检查未发现错误，以下情况需要维护者审核：**\n\n{bullets(human)}")
        (ROOT / path).write_text(text, encoding="utf-8")
        git("add", "--", path)
        u = issue["user"]
        title = safe(world().entries[added[0]["id"]].title, 100)
        git("commit", "-q", f"--author={u['login']} <{u['id']}+{u['login']}@users.noreply.github.com>", "-m", f"{title} (#{n})")
        if subprocess.run(["git", "push", "-q", "origin", "HEAD:main"], cwd=ROOT).returncode == 0:
            break
    else:
        raise RuntimeError("推送失败，已重试三次")
    x = world().entries[added[0]["id"]]
    say(n, f"已发布：[{safe(x.title)}]({url(x)})。页面将在几分钟内生成。该记录被引用或验证时，会在此处通知。")
    api(f"repos/{REPO}/issues/{n}", "PATCH", state="closed", state_reason="completed")
    notify(added, n)


if __name__ == "__main__":
    main()
