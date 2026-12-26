"""按账号展示当前研究和跨账号反馈，保留完整的历史署名。"""
import re
from collections import Counter, defaultdict

from community.activity import Activity, relation
from credits import profile_credit
from discovery.pages import heading, jump, path, status
from lib import archived, tr, word
from page_parts import NOTE, link, local, plain, switch


def _login(x):
    # 与旧个人页使用相同的文件名，显示时保留原署名的大小写。
    return re.sub(r"[^a-z0-9-]", "", x.get("by").lower())


def _record(x, here, limit=240):
    return link(x, here, plain(x.name(), limit) or x.id)


def _work(a, here, items):
    if not items:
        return [tr("暂无当前研究记录，历史署名见下方。", "No current research records. See the credits below."), ""]
    topics = Counter(a.catalog.topic(x) for x in items)
    out = [tr("## 参与的课题", "## Topics"), ""]
    for topic, count in topics.items():
        top = a.w.entries.get(topic)
        name = _record(top, here) if top and not top.hidden else tr("课题不可见", "Topic unavailable")
        out.append(f"- {name} · " + tr(f"{count} 条", "1 record" if count == 1 else f"{count} records"))
    out += ["", tr("## 最近工作", "## Recent work"), ""]
    for x in items[:5]:
        date = plain(f"{x.at[:4]}-{x.at[4:6]}-{x.at[6:8]}") + " · " if x.at else ""
        out.append(f"- {date}{_record(x, here)} · {status(a.catalog, x)}")
    out += ["", tr("只计公开记录的最新版本，含迁入记录，不计课题首页、题库分组和工程归档。最近工作最多列 5 条，日期为 UTC。",
                   "Counts include the latest public versions and imports, excluding topic roots, pool groups and engineering archives. Up to five recent records are shown, dated in UTC."), ""]
    return out


def _feedback(w, here, edges, incoming):
    title = tr("别人如何回应我的工作", "How others responded to my work") if incoming else tr("我帮到了谁", "How I helped others")
    out = [f"## {title} ({len(edges)})", ""]
    if not edges:
        return out + [tr("暂无跨账号记录。", "No cross-account activity yet."), ""]
    out += [tr("| 对方 | 对方的新记录 | 关系 | 我的原记录 |", "| Account | Their new record | Relation | My original record |") if incoming else
            tr("| 对方 | 我的新记录 | 关系 | 对方的原记录 |", "| Account | My new record | Relation | Their original record |"),
            "|---|---|---|---|"]
    for e in edges[:5]:
        other = e.source if incoming else e.target
        login, name = _login(other), plain(other.get("by"), 40)
        author = f"[{name}]({local(login + '.md')})" if login else name
        kinds = tr("、", ", ").join(relation(k) for k in e.kinds)
        if "verify" in e.kinds:
            kinds += " (" + word(w.result(e.source)) + ")"
        out.append(f"| {author} | {_record(e.source, here, 90)} | {kinds} | {_record(e.target, here, 90)} |")
    return out + [""]


def _history(a, login, here, items):
    w = a.w
    out = profile_credit(w, login, here, _record, local)
    title = tr("## 署名记录", "## Authored records")
    if title not in out and any(not archived(x.problem) for x in items):
        out += [title, ""]
    for x in items:
        if archived(x.problem):
            continue
        if x.hidden:
            out.append("- " + tr("已隐藏的记录", "Hidden record"))
            continue
        used = {u.id: u for u in w.users.get(x.id, []) + w.children(x.id)
                if not u.hidden and _login(u) != login}
        state = status(a.catalog, x)
        line = f"- {_record(x, here)}" + tr(f"（{state}）", f" ({state})")
        if used:
            line += tr("；他人的后续研究：", "; follow-up research by others: ")
            line += tr("、", ", ").join(_record(u, here) for u in list(used.values())[:5])
        out.append(line)
    return out


def pages(a: Activity):
    history, current = defaultdict(list), defaultdict(list)
    incoming, outgoing = defaultdict(list), defaultdict(list)
    for x in sorted(a.w.entries.values(), key=lambda x: x.at):
        if not x.get("pool") and (login := _login(x)):
            history[login].append(x)
    for x in a.items:
        current[_login(x)].append(x)
    for e in a.edges:
        incoming[_login(e.target)].append(e)
        outgoing[_login(e.source)].append(e)

    title = tr("作者导航", "Author directory")
    index = heading(path("people"), title)
    index += [tr("按 GitHub 账号字母顺序排列。打开个人页查看研究、反馈和历史署名。",
                 "Browse by GitHub username for research, feedback and historical credits."), ""]
    for login, items in sorted(history.items()):
        name = plain(items[0].get("by"), 40)
        here = local(f"people/{login}.md")
        if any(not x.hidden for x in items):
            index.append(f"- [{name}](../../{here})")
        nav = [switch(f"{login}.md"), jump(here, "people", title), jump(here, "index", tr("研究综述", "Topic guides"))]
        out = [NOTE + f"# {name}", "", " · ".join(nav), ""]
        out += _work(a, here, current[login])
        if current[login]:
            out += _feedback(a.w, here, incoming[login], True)
            out += _feedback(a.w, here, outgoing[login], False)
            out += [tr("以不同的 GitHub 账号近似区分参与者，忽略大小写。只计直接关系，同一对记录计一次，每栏列最近 5 对。验证可能有分歧，引用和接续不表示认同。",
                       "Distinct GitHub accounts stand in for participants, ignoring case. Each directly related pair of records counts once. Each section shows up to five recent pairs. Checks may disagree, and citations and follow-ups need not imply agreement."), ""]
        out += _history(a, login, here, items)
        yield here, "\n".join(out)
    yield path("people"), "\n".join(index)
