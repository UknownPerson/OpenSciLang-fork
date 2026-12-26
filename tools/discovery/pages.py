"""Render the shared catalog as bilingual GitHub pages, without writing to disk."""
import os

from lib import tr, word
from page_parts import NOTE, URL, link, local, plain, state_of, switch

DIRECTORY = "community/pages"
HELP = f"{URL}/issues?q=is%3Aissue+is%3Aopen+%22%5BHelp%5D%22+in%3Atitle"


def path(name):
    return local(f"{DIRECTORY}/{name}.md")


def jump(here, name, label):
    href = os.path.relpath(path(name), os.path.dirname(here) or ".").replace(os.sep, "/")
    return f"[{label}]({href})"


def record(here, x, label=None):
    return link(x, here, plain(label or x.name(), 170))


def status(c, x):
    # Keep the result of a verification separate from the status of that record.
    if x.get("result") == "replaces":
        return word(c.w.status(x.id))
    return state_of(c.w, x)


def heading(here, title):
    home = tr("zh/README.md", "README.md")
    url = os.path.relpath(home, os.path.dirname(here)).replace(os.sep, "/")
    links = [switch(os.path.basename(here).replace(".zh.md", ".md")), f"[OpenSciLang]({url})"]
    for name, label in (("index", tr("研究综述", "Topic guides")), ("cases", tr("科学悬案", "Open cases")),
                        ("attempts", tr("失败与受阻的尝试", "Unsuccessful and incomplete work")),
                        ("people", tr("个人空间", "People")), ("help", tr("互助任务", "Help")),
                        ("study", tr("方法观察", "Research methods"))):
        if here != path(name):
            links.append(jump(here, name, label))
    return [NOTE + "# " + plain(title), "", " · ".join(links), ""]


def highlights(c, here):
    """Keep the front page short. A new result need not be the weekly pick."""
    picks = list(c.featured())
    if not picks:
        return ""
    more = jump(here, "index", tr("更多研究进展", "More research updates"))
    lines = [tr("## 本周科学悬案", "## This week’s open cases"), ""]
    for x in picks:
        name = c.w.entries[c.topic(x)].name()
        lines.append(f"- **{plain(name)}**　{record(here, x, c.text(x, 'case'))}")
    latest = max((x for t in c.topics for x in c.records(t)), key=lambda x: (x.at, x.id))
    lines += ["", tr("最近一条记录", "Latest record") + f" · {record(here, latest)} · {status(c, latest)} · {more}"]
    return "\n".join(lines)


def sources(c, x, here):
    refs = [record(here, x, tr("原记录", "Record")), status(c, x)]
    for i, other in enumerate(c.notes[x.id].get("sources", []), 1):
        source = c.w.entries[other]
        refs.append(record(here, source, tr(f"相关记录 {i}", f"Source {i}")) + " · " + status(c, source))
    return " · ".join(refs)


def overview(c, here):
    yield from heading(here, tr("从一个问题开始", "Start with a question"))
    form = f"{URL}/issues/new?template={tr('zh-', '')}help.yml"
    yield tr(f"有个问题还说不清楚？[直接求助]({form})，写一句你想弄明白的事就可以。也可以[帮别人找线索]({HELP})。",
             f"Have a question? [Ask for help]({form}) in your own words or [help someone else]({HELP}).")
    yield ""
    yield tr("求助是公开讨论。得到线索后，请在原讨论中反馈。想留下可验证的结果，打开相关记录，在页末提交研究结果，再把记录链接贴回讨论。",
             "Requests are public discussions. Tell the person who helped what worked. To publish a checkable result, use the form at the end of a related record and link the new record back to the discussion.")
    yield ""
    yield tr("## 选一个课题", "## Pick a topic")
    yield ""
    for topic in c.topics:
        top, items = c.w.entries[topic], c.records(topic)
        title = jump(here, f"topics/{topic}", plain(top.name()))
        yield "### " + title
        yield ""
        lead = next((x for x in items if x.id in c.notes), None)
        if lead:
            yield plain(c.text(lead, "finding"), 400)
            yield ""
            yield sources(c, lead, here)
        else:
            yield plain(top.sections().get("背景", "") or top.name())
        yield ""
        yield (record(here, top, tr("研究要求和全部记录", "Requirements and records")) + " · " +
               jump(here, f"topics/{topic}", tr("读综述，找下一步", "Read the guide and find a task")))
        yield ""
    yield tr("## 最近的研究记录", "## Recently posted")
    yield ""
    items = (x for t in c.topics for x in c.records(t))
    for x in sorted(items, key=lambda e: (e.at, e.id), reverse=True)[:6]:
        yield f"- {x.at[:4]}-{x.at[4:6]}-{x.at[6:8]} · {record(here, x)} · {status(c, x)}"


def topic_guide(c, topic, here):
    top = c.w.entries[topic]
    yield from heading(here, top.name())
    yield record(here, top, tr("课题背景、研究要求与全部记录", "Background, requirements and records"))
    yield ""
    yield tr("以下导读概括原记录，验证状态随社区复核更新。引用结论前请读原文和适用条件。",
             "These notes summarise the cited records. Verification status follows community checks. Read the source and its limits before citing a finding.")
    yield ""
    for x in c.records(topic):
        if x.id in c.notes:
            yield "### " + record(here, x)
            yield ""
            yield plain(c.text(x, "finding"), 500)
            yield ""
            if c.active(x):
                yield tr("**可以继续做**　", "**Try next**　") + plain(c.text(x, "next"), 440)
                yield ""
            yield sources(c, x, here)
            yield ""
    for title, items in [(tr("正在征集和待核查的问题", "Open calls and checks"), c.cases),
                         (tr("失败与受阻的尝试", "Unsuccessful and incomplete work"), c.attempts),
                         (tr("最近更新", "Recent records"), c.records(topic)[:5])]:
        rows = [x for x in items if c.topic(x) == topic]
        if rows:
            yield "## " + title
            yield ""
            for x in rows:
                yield f"- {record(here, x)} · {status(c, x)}"
            yield ""


def board(c, here, cases):
    items = c.cases if cases else c.attempts
    if cases:
        yield from heading(here, tr("科学悬案", "Open cases"))
        yield tr("先选一个问题，核对一项证据也有价值。想独立盲读论文，请先[领取题面](../../problems/paper-check/READING.zh.md)，再看记录。",
                 "Pick a question. Even one piece of evidence can help. For a blind paper check, [get the prompt](../../problems/paper-check/READING.md) before reading the records.")
    else:
        yield from heading(here, tr("失败与受阻的尝试", "Unsuccessful and incomplete work"))
        yield tr("这里收录有明确局限的尝试和标记为“未得到结论”的记录。局部受阻不代表方法无效。重试时请说明新增的资料、改变的条件和仍未覆盖的范围。",
                 "This collection includes documented limitations and records marked inconclusive. A setback need not invalidate a method. When retrying, describe new evidence, changed conditions and remaining gaps.")
    yield ""
    yield tr("打开原记录查看依据和参与方式。也可在本地搜索，示例", "Open the record for evidence and ways to contribute. Try a local search with") + f" `python3 tools/hub.py discover {'cases' if cases else 'attempts'} --search {tr('凌星', 'transit')}`"
    if not cases:
        yield ""
        yield tr("想留下自己的尝试？在原记录页末提交结果时选择“未得到结论的尝试”，写下卡住的一步和重试条件。",
                 "To share your own work, choose “Inconclusive attempt” on the result form at the end of a record. Describe the obstacle and when to try again.")
    yield ""
    if not items:
        yield tr("暂无符合条件的记录。", "No matching records yet.")
    for topic in dict.fromkeys(c.topic(x) for x in items):
        rows = [x for x in items if c.topic(x) == topic]
        top = c.w.entries[topic]
        guide = jump(here, f"topics/{topic}", plain(top.name())) if topic in c.topics else record(here, top)
        yield "## " + guide
        yield ""
        key = "case" if cases else "limit"
        for x in rows:
            if key not in c.notes.get(x.id, {}):
                continue
            yield "### " + plain(c.text(x, "case") if cases else x.name(), 240)
            yield ""
            yield plain(c.text(x, "finding" if cases else "limit"), 500)
            yield ""
            yield tr("**下一步**　", "**Next step**　") + plain(c.text(x, "next"), 440)
            yield ""
            yield sources(c, x, here)
            yield ""
        rest = [x for x in rows if key not in c.notes.get(x.id, {})]
        if rest:
            yield tr("### 公开征集与分歧", "### Open calls and disagreements") if cases else tr("### 未得到结论的记录", "### Inconclusive records")
            yield ""
            for x in rest:
                yield f"- {record(here, x)} · {status(c, x)}"
                if not cases and not x.get("moved_by"):
                    yield "  - " + plain(c.text(x, "limit"))
                if (cases and (x.id in c.notes or x.claim)) or (not cases and x.gap):
                    yield "  - " + plain(c.text(x, "next"))
            yield ""


def pages(c):
    out = {path("index"): "\n".join(overview(c, path("index")))}
    for name in ("cases", "attempts"):
        out[path(name)] = "\n".join(board(c, path(name), name == "cases"))
    for topic in c.topics:
        here = path(f"topics/{topic}")
        out[here] = "\n".join(topic_guide(c, topic, here))
    return out
