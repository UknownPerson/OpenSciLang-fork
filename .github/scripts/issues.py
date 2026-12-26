"""为公开征集的问题创建 Issue，关联到上级问题，并在任意一层有新记录时更新。解答经他人验证或记录删除后关闭 Issue，长期问题不自动关闭。可以重复运行。"""
import re
from urllib.parse import quote
from common import REPO, api, pages, safe, say, url
from lib import use, world

LABEL = "help wanted"
# 是否为长期问题 -> 关闭条件的说明
ENDS = {False: ("This issue closes automatically once a solution has been submitted and another account has verified it.",
                "提交的解答经另一个账号验证一致后，此 Issue 自动关闭。"),
        True: ("This is a long-term question. The issue stays open as results are added.",
               "这是长期问题，有新结果时此 Issue 不会自动关闭。")}


def main():
    w, known = world(), {}
    for i in pages(f"repos/{REPO}/issues?state=all&creator={quote('github-actions[bot]')}"):
        m = re.search(r"<!-- 条目 (\S+) -->", i.get("body") or "")
        if m:
            known[m[1]] = i
    for xid, i in known.items():
        title = "Call for participation: hidden record / 已隐藏的记录"
        if xid in w.entries and w.entries[xid].hidden and i["title"] != title:
            api(f"repos/{REPO}/issues/{i['number']}", "PATCH", state="closed", title=title)
        elif xid not in w.entries and i["state"] == "open":  # 记录已被删除
            say(i["number"], "The record has been removed from the repository, so this issue is closed.\n\n对应的记录已从仓库中删除，关闭此 Issue。")
            api(f"repos/{REPO}/issues/{i['number']}", "PATCH", state="closed")
    calls = sorted((x for x in w.entries.values() if x.get("call") == "yes"), key=lambda x: (len(w.chain(x.id)), x.at))
    news = {}  # 每条记录只通知一个 Issue：被解答的问题，或最近的上级问题
    for e in sorted(w.entries.values(), key=lambda e: (e.at, e.id)):
        if e.get("call") != "yes" and not e.hidden:
            news.setdefault(w.owner(e), []).append(e)
    for x in calls:
        names, links = {}, {}
        for lang in ("en", "zh"):
            use(lang)
            names[lang], links[lang] = safe(x.name(), 200), url(x)
        use("en")
        # 标题有翻译时同时显示两种语言；GitHub 限制标题为 256 个字符
        title = f"Call for participation: {' / '.join(dict.fromkeys(names.values()))}"[:250]
        body = (f"<!-- 条目 {x.id} -->\n[View the full record]({links['en']})\n\n"
                "This issue is for discussing the question. Before starting, you can describe your plan here to avoid duplicate work. Subscribe to receive updates. Comments do not become records automatically.\n\n"
                f"{ENDS[x.ongoing][0]}\n\n"
                f"To participate, send “Please contribute to the research at https://github.com/{REPO}. Work on record {x.id}.” to an AI assistant that can run commands, "
                f"or [submit a result through the web](https://github.com/{REPO}/issues/new?template=contribute.yml&entry={quote(x.id)}).\n\n---\n\n"
                f"[查看完整记录]({links['zh']})\n\n"
                "此 Issue 用于讨论该问题。开始研究前，可以在此说明计划，避免重复工作。订阅（Subscribe）后会收到进展通知。讨论内容不会自动成为研究记录。\n\n"
                f"{ENDS[x.ongoing][1]}\n\n"
                f"参与方式：将“请参与 https://github.com/{REPO} 的研究，处理记录 {x.id}。”发送给能够运行命令的 AI 助手，"
                f"或[通过网页提交研究结果](https://github.com/{REPO}/issues/new?template=zh-contribute.yml&entry={quote(x.id)})。")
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
        # 长期问题保持现状，维护者可以手动关闭
        state = i["state"] if x.ongoing else "closed" if w.mark(x.id) == "已解决" else "open"
        told = {m for c in pages(f"repos/{REPO}/issues/{n}/comments") for m in re.findall(r"<!-- 记录 (\S+) -->", c["body"])}
        new = [e for e in news.get(x.id, []) if e.id not in told][:20]
        if new:
            say(n, "".join(f"<!-- 记录 {e.id} -->" for e in new) + "\nNew records / 新增记录：\n\n" + "\n".join(f"- [{safe(e.name(), 240)}]({url(e)}), {safe(e.get('by'), 40)}" for e in new))
        if (i["title"], (i["body"] or "").replace("\r\n", "\n"), i["state"]) != (title, body, state):
            api(f"repos/{REPO}/issues/{n}", "PATCH", title=title, body=body, state=state, labels=[LABEL])


if __name__ == "__main__":
    main()
