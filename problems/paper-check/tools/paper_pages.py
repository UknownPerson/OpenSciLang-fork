"""Generate the Paper checks catalogue without creating research records."""
from collections import defaultdict
import re
from urllib.parse import quote

from lib import tr, use, word
from papers import Catalog, FIELDS, TRACKS, checks_by_target, record_keys


def progress(w, groups, suffix, label):
    """Count distinct first-level claims with a current other-account check."""
    targets = checks_by_target(w, (x for rows in groups.values() for x, _ in rows))
    checked = [(x, others) for x, others in targets.values() if others]
    lines = [label("## 独立复核进度", "## Independent checks"), "",
             label(f"原始研究 {len(targets)} 条，其中 {len(checked)} 条有其他账号的有效复核，"
                   f"{len(targets) - len(checked)} 条尚无。每条研究只计一次，范围以复核记录为准。",
                   f"{len(checked)} of {len(targets)} original records have a current check by another account. "
                   f"{len(targets) - len(checked)} remain. Each original counts once. See each check for its scope."), ""]
    lines += [label("按最新版本领取待复核记录", "List current records awaiting checks") +
              " · `python3 tools/hub.py papers --pending --limit 40`", ""]
    if checked:
        lines += [label("| 研究 | 独立复核 | 比对结果 | 实际复核范围 |", "| Original | Check | Result | Scope |"),
                  "|---|---|---|---|"]
        def link(x):
            return f"[{title(x.name())}](../../../{x.problem}/pages/{x.id}{suffix})"
        for x, others in sorted(checked, key=lambda row: row[0].id):
            for r in others:
                lines.append(f"| {link(x)} | {link(r)} | {word(w.result(r))} | {title(r.get('redid'))} |")
        lines.append("")
    return lines


def records_page(w, cat, suffix, header, label):
    """Display existing records once per ID, including papers filed under classic models."""
    groups = defaultdict(list)
    for xid in w.topic_records("paper-check"):
        if xid == "paper-check":
            continue
        x = w.entries[xid]
        keys = list(record_keys(x))
        target = w.entries.get(x.get("about"))
        if not keys and target and not target.hidden:
            keys = list(record_keys(target))
        key = next((k for k in keys if k.startswith("10.")), keys[0] if keys else "")
        task = cat.by_key.get(key)
        if x.get("result") in ("holds", "fails", "partly"):
            group = label("复核记录", "Verification records")
        elif x.problem == "paper-check":
            group = label("本课题", "This topic")
        elif task and cat.flags.get(task["id"], {}).get("flag") == "editorial":
            group = label("社论复查", "Editorial checks")
        elif task:
            field = cat.tracks[task["track"]]["field"]
            group = label(field, FIELDS[field])
        else:
            group = label("其他论文与预印本", "Other papers and preprints")
        groups[group].append((x, task["id"] if task else key))
    count = sum(map(len, groups.values()))
    items = header("records", label(f"论文复核 · 全部 {count} 条记录", f"Paper checks · All {count} records"))
    items += [label("下表含结论。要独立盲读，请先到[候选论文库](index.zh.md)按方向选题。记录按编号去重，同篇论文可以有不同的研究。迁入记录保留原署名、链接及验证状态。",
                    "Titles may reveal conclusions. For blind reading, first choose from the [catalogue](index.md). Each ID appears once. Multiple studies can address one paper. Original attribution, links and verification states are preserved."), "",
              label("用末列编号生成题面", "Use the last column to prepare a prompt") + " · `python3 tools/hub.py blind start ID`", ""]
    items += progress(w, groups, suffix, label)
    for group, entries in groups.items():
        items += [f"## {group} · {len(entries)}", "",
                  label("| 研究记录 | 作者 | 类型 | 验证状态 | 盲读编号 |", "| Record | Author | Type | Status | Reading ID |"),
                  "|---|---|---|---|---|"]
        for x, key in sorted(entries, key=lambda pair: pair[0].id):
            url = f"../../../{x.problem}/pages/{x.id}{suffix}"
            by = title(x.get("by")).replace("@", "＠")
            kind = word(x.get("kind")) or "—"
            items.append(f"| [{title(x.name())}]({url}) | {by} | {title(kind)} | {word(w.status(x.id))} | `{key or '—'}` |")
        items.append("")
    return "\n".join(items)


def title(text):
    text = " ".join(text.split()).replace("@", "＠").replace("|", "｜").replace("<", "＜").replace(">", "＞")
    return re.sub(r"([\\\[\]*_`])", r"\\\1", text)


def pages(w, note):
    cat = Catalog(w)
    groups = defaultdict(list)
    for key, t in cat.by_key.items():
        groups[t["track"]].append(cat.info(key))
    for suffix in (".md", ".zh.md"):
        zh = suffix == ".zh.md"
        def label(cn, en):
            return cn if zh else en

        def header(slug, name):
            switch = f"[English]({slug}.md)" if zh else f"[中文]({slug}.zh.md)"
            return [note + "# " + name, "", f"[{label('论文复核', 'Paper checks')}](../../README{suffix}) · "
                    f"[{label('盲读说明', 'Blind reading')}](../../READING{suffix}) · " + switch, ""]

        folder = "problems/paper-check/pages/catalog/"
        if "paper-check" in w.entries:
            previous = tr("zh", "en")
            try:
                use("zh" if zh else "en")
                records_view = records_page(w, cat, suffix, header, label)
            finally:
                use(previous)
            yield folder + "records" + suffix, records_view
        index = header("index", label("候选论文库", "Candidate papers"))
        index += [label("以下是研究线索，不计入正式研究成果。选择方向，再按题名打开原文。盲读时只给新会话发送题面。",
                        "These are leads, not research results. Choose a subject and open a paper. Send only the prompt to a fresh reader."),
                  "", label("候选论文", "Papers") + f" **{len(cat.tasks):,}** · " +
                  label("已有记录关联的论文", "Papers linked to records") + f" **{len(cat.records.keys() & cat.by_key.keys()):,}** · " +
                  label("默认抽样排除", "Excluded from default sampling") + f" **{len(cat.flags)}**", "",
                  label("[全部研究记录（含结论）](records.zh.md)", "[All research records (contains findings)](records.md)"), "",
                  "`python3 tools/hub.py blind start`", ""]
        for field, english in FIELDS.items():
            index += ["## " + label(field, english), "",
                      label("| 方向 | 论文 | 有关联的论文 | 有待验证记录的论文 |", "| Subject | Papers | Linked | With unverified records |"),
                      "|---|---:|---:|---:|"]
            for tid, track in cat.tracks.items():
                if track["field"] != field:
                    continue
                name = label(track["title"], TRACKS[tid])
                items = groups[tid]
                linked = sum(bool(p["records"]) for p in items)
                unchecked = sum(bool(p["unverified"]) for p in items)
                jump = f"[{unchecked}]({tid}{suffix}#pending)" if unchecked else "0"
                index.append(f"| [{name}]({tid}{suffix}) | {len(items)} | {linked} | {jump} |")
                lines = header(tid, name)
                lines += [f"[{label('全部方向', 'All subjects')}](index{suffix}) · `python3 tools/hub.py blind start --track {tid}`", "",
                          label("点击题名查看论文，点击数字查看相关记录。盲读请先保存首答，再看社区结论。社论及主题不符的条目默认不参与抽样。",
                                "Select a title for the source or a number for a record. Save a first answer before opening records. Editorials and mismatches are excluded from default sampling."),
                          "", label("用任务编号生成题面", "Substitute a task ID to prepare a prompt") + " · `python3 tools/hub.py blind start ID`", ""]
                table = [label("| 年份 | 论文 | 任务编号 | 相关记录 |", "| Year | Paper | Task ID | Records |"), "|---|---|---|---|"]
                if unchecked:
                    lines += ["<a id=\"pending\"></a>", "", label("## 待独立验证", "## Awaiting independent checks"), "", *table]
                else:
                    lines += table
                other = []
                for p in sorted(items, key=lambda p: (-p["year"], p["title"].casefold(), p["id"])):
                    records = cat.records.get(p["key"], [])
                    links = " ".join(f"[{i}](../../../{x.problem}/pages/{x.id}{suffix})" for i, x in enumerate(records, 1))
                    flag = {"editorial": label("社论", "Editorial"),
                            "topic_mismatch": label("主题不符", "Topic mismatch")}.get(p["flag"], "")
                    url = quote(p["url"], safe="/:.-_")
                    dest = other if unchecked and not p["unverified"] else lines
                    dest.append(f"| {p['year']} | [{title(p['title'])}]({url}) {flag} | `{p['id']}` | {links or '—'} |")
                if other:
                    lines += ["", label("## 其他候选论文", "## Other candidates"), "", *table, *other]
                yield folder + tid + suffix, "\n".join(lines)
            index.append("")
        yield folder + "index" + suffix, "\n".join(index)
