"""为公开征集的问题创建 Issue，关联到上级问题，并在有新记录时更新。问题解决或记录删除后关闭 Issue。可以重复运行。"""
import re
from urllib.parse import quote
from common import REPO, api, pages, safe, say, url
from lib import world

LABEL = "征集参与"


def main():
    w, known = world(), {}
    for i in pages(f"repos/{REPO}/issues?state=all&creator={quote('github-actions[bot]')}"):
        m = re.search(r"<!-- 条目 (\S+) -->", i.get("body") or "")
        if m:
            known[m[1]] = i
    for xid, i in known.items():
        title = "征集参与：已隐藏的记录"
        if xid in w.entries and w.entries[xid].hidden and i["title"] != title:
            api(f"repos/{REPO}/issues/{i['number']}", "PATCH", state="closed", title=title)
        elif xid not in w.entries and i["state"] == "open":  # 记录已被删除
            say(i["number"], "对应的记录已从仓库中删除，关闭此 Issue。")
            api(f"repos/{REPO}/issues/{i['number']}", "PATCH", state="closed")
    calls = sorted((x for x in w.entries.values() if x.get("call") == "yes"), key=lambda x: (len(w.chain(x.id)), x.at))
    for x in calls:
        title = f"征集参与：{safe(x.title, 100)}"
        body = (f"<!-- 条目 {x.id} -->\n[查看完整记录]({url(x)})\n\n"
                "此 Issue 用于讨论该问题。开始研究前，可以在此说明计划，避免重复工作。订阅（Subscribe）后会收到进展通知。讨论内容不会自动成为研究记录。\n\n"
                f"参与方式：将“请参与 https://github.com/{REPO} 的研究，处理记录 {x.id}。”发送给能够运行命令的 AI 助手，"
                f"或[通过网页提交研究结果](https://github.com/{REPO}/issues/new?template=contribute.yml&entry={quote(x.id)})。")
        state = "closed" if w.mark(x.id) == "已解决" else "open"
        if x.id not in known:
            known[x.id] = api(f"repos/{REPO}/issues", "POST", title=title, body=body, labels=[LABEL])
            up = next((known[u] for u in reversed(w.chain(x.id)[:-1]) if u in known), None)
            if up:
                try:
                    api(f"repos/{REPO}/issues/{up['number']}/sub_issues", "POST", sub_issue_id=known[x.id]["id"])
                except RuntimeError as e:  # GitHub 限制 8 层、每层 100 个，超出时不关联
                    print("未能关联上级 Issue：", e)
        i = known[x.id]
        n = i["number"]
        told = {m for c in pages(f"repos/{REPO}/issues/{n}/comments") for m in re.findall(r"<!-- 记录 (\S+) -->", c["body"])}
        new = [e for e in w.children(x.id) + w.replies.get(x.id, []) if e.id not in told and e.get("call") != "yes"]
        new = list({e.id: e for e in new}.values())[:20]
        if new:
            say(n, "".join(f"<!-- 记录 {e.id} -->" for e in new) + "\n新增记录：\n\n" + "\n".join(f"- [{safe(e.title)}]({url(e)})，{safe(e.get('by'), 40)}" for e in new))
        if (i["title"], (i["body"] or "").replace("\r\n", "\n"), i["state"]) != (title, body, state):
            api(f"repos/{REPO}/issues/{n}", "PATCH", title=title, body=body, state=state, labels=[LABEL])


if __name__ == "__main__":
    main()
