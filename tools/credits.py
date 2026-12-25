"""Prior work credited in the 2026 OpenSciLang migration."""
import hashlib
import json
from pathlib import Path

from lib import tr

SOURCE = "https://github.com/Ephemeral6/OpenSciLang"
CREDITS = json.loads(Path(__file__).with_name("legacy_credits.json").read_text(encoding="utf-8"))


def provenance(x):
    """Match the source as well as the ID. Never expose hidden records."""
    item = CREDITS["records"].get(x.id)
    if not item or x.hidden or x.get("by") != item["author"]:
        return {}
    digest = hashlib.sha256(x.get("source").encode()).hexdigest()[:16]
    return item if digest == item["source"] else {}


def reference(sha):
    return f"[{sha[:8]}]({SOURCE}/commit/{sha})"


def references(shas):
    return " · ".join(reference(s) for s in shas)


def record_credit(x):
    item = provenance(x)
    lines = []
    for who, edits in item.get("edits", {}).items():
        refs = []
        for sha, rows in edits.items():
            loc = ", ".join(str(i) for i in rows)
            refs.append(f"{reference(sha)} · [L{loc}]({x.get('source')}#L{rows[0]})")
        count = sum(map(len, edits.values()))
        lines.append(tr(f"原稿修订：{who}，原文件保留 {count} 行。", f"Source edits by {who}, {count} lines retained. ") + " · ".join(refs))
    for who, shas in item.get("joint", {}).items():
        lines.append(tr(f"原提交联合署名：{who}。", f"Original commit co-author: {who}. ") + references(shas))
    if item.get("adapted"):
        lines.append(tr("迁入整理或修订由 UknownPerson 完成。", "Edited for migration by UknownPerson. "))
    return [f"- {line.rstrip()}" for line in lines] + [""] if lines else []


def profile_credit(w, login, here, link, local):
    if "engineering" not in w.entries or w.entries["engineering"].hidden:
        return []
    name = next((u for u in CREDITS["people"] if u.lower() == login), None)
    if not name:
        return []
    stats = CREDITS["people"][name]
    n, plus, minus = stats["commits"], stats["added"], stats["deleted"]
    files, lines = stats["files"], stats["text_lines"]
    log = "../problems/engineering/files/engineering/history.tsv"
    guide = "../" + local("archive/README.md")
    out = [
        tr("## 原项目贡献", "## Original project contributions"), "",
        tr(f"原仓库共 {n} 次署名提交，新增 {plus:,} 行，删除 {minus:,} 行。含联合署名，不计合并提交。",
           f"Original repository: {n} credited commits, {plus:,} additions and {minus:,} deletions. Includes co-authors and excludes merges."), "",
        tr(f"工程归档中有 {files} 个文件包含该账号的工作，保留文本 {lines:,} 行。行数按最后一次修改归属，不能衡量研究贡献大小。",
           f"The archive includes this account’s work in {files} files, with {lines:,} retained text lines. Last-edit counts do not measure scientific merit."), "",
        tr(f"[历史明细]({log}) · [归档与还原]({guide})", f"[File history]({log}) · [Archive and restoration]({guide})"), "",
    ]
    edits, jointly, adapted = [], [], []
    for key in CREDITS["records"]:
        x = w.entries.get(key)
        if not x:
            continue
        data = provenance(x)
        changes = data.get("edits", {}).get(name, {})
        if changes:
            retained = sum(map(len, changes.values()))
            edits.append(f"- {link(x, here)} · " + tr(f"修订 {retained} 行", f"{retained} lines edited"))
        if name in data.get("joint", {}):
            jointly.append(f"- {link(x, here)} · " + references(data["joint"][name]))
        if name == "UknownPerson" and data.get("adapted"):
            adapted.append(f"- {link(x, here)} · PR #{data['adapted']}")
    for heading, refs in [(tr("原稿修订", "Source edits"), edits),
                          (tr("原提交联合署名", "Co-authored commits"), jointly),
                          (tr("迁入整理与修订", "Migration edits"), adapted)]:
        if refs:
            out += [f"## {heading} ({len(refs)})", "", *refs, ""]
    packets = [x for x in w.entries.values() if x.problem == "engineering" and x.id != x.problem
               and x.get("by") == name and not x.hidden]
    if packets:
        out += [tr("## 工程档案", "## Engineering archive"), ""]
        out += ["- " + link(x, here) for x in sorted(packets, key=lambda x: x.id)] + [""]
    if any(not x.hidden and x.problem != "engineering" and not x.get("pool")
           and x.get("by") == name for x in w.entries.values()):
        out += [tr("## 署名记录", "## Authored records"), ""]
    return out
