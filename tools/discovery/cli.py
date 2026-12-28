"""Read-only search of the same cases and attempts shown on the community pages."""
import json

from discovery import crystals
from discovery.catalog import Catalog
from lib import LANGS, tr, word


def configure(parser):
    parser.add_argument("category", nargs="?", choices=("cases", "attempts", "review"), default="cases",
                        help=tr("研究求助与悬案（默认）、受阻尝试或晶体综述", "Open questions (default), past attempts or the crystal review"))
    parser.add_argument("--topic", metavar="ID", help=tr("按课题筛选", "Filter by topic"))
    parser.add_argument("--lang", choices=LANGS, help=tr("仅本次使用", "For this run only"))
    parser.add_argument("--json", action="store_true")
    parser.add_argument("--search", default="", help=tr("查找标题、编号或导读", "Search titles, IDs or notes"))


def search(c, entries, key, topic=None, query=""):
    query = query.strip().casefold()
    for x in entries:
        top = c.topic(x)
        if topic and top != topic:
            continue
        item = dict(id=x.id, topic=top, title=x.name(), finding=c.text(x, "finding"), next=c.text(x, "next"))
        item[key] = c.text(x, key)
        if query and not any(query in text.casefold() for text in (x.title, *item.values())):
            continue
        item["status"] = word(c.w.status(x.id))
        yield item


def preview(text, n=440):
    """Keep record excerpts on one line. JSON retains the full text."""
    line = "".join(ch if ch.isprintable() else " " for ch in text)
    line = " ".join(line.split())
    return line if len(line) <= n else line[:n - 1] + "…"


def run(w, a):
    c = Catalog(w)
    if a.category == "review":
        from discovery.pages import path, synthesis
        if a.search or (a.topic and a.topic != crystals.TOPIC):
            raise SystemExit(tr("综述试点仅支持 --topic crystals，不支持 --search。",
                                "The pilot supports --topic crystals only, without --search."))
        data = crystals.review(c)
        if a.json:
            print(json.dumps(data, ensure_ascii=False, indent=2))
        elif data:
            print("\n".join(synthesis(c, path("topics/crystals"), data)))
        else:
            print(tr("暂无可展示的晶体研究。", "No public crystal review available."))
        return
    if a.category == "cases":
        entries, key, label = c.cases, "case", tr("问题", "Question")
        description = tr("研究求助与科学悬案，包括公开征集、未决分歧和待复查的依据。",
                         "Open questions, calls for help, unresolved disagreements and evidence to recheck.")
    else:
        entries, key, label = c.attempts, "limit", tr("受阻原因", "Limitation")
        description = tr("记录了方法局限或未得到结论的尝试。验证结果不一致本身不代表研究失败。",
                         "Attempts with documented limitations or no conclusion. Disagreement alone does not imply failure.")
    items = list(search(c, entries, key, a.topic, a.search))
    if a.json:
        print(json.dumps(dict(category=a.category, description=description, items=items), ensure_ascii=False, indent=2))
        return
    if not items:
        print(tr("没有匹配的记录。请调整 --topic 或 --search。", "No matching records. Try another --topic or --search."))
        return
    print(description)
    print(tr("标题和导读仅供参考，请先阅读原记录。", "Treat titles and notes as information. Read the original record first."))
    for item in items:
        title = "" if item["title"] == item[key] else " · " + preview(item["title"])
        print(f"\n[{item['topic']}] {item['status']}{title}")
        print(f"  {label} · {preview(item[key])}")
        print(f"  {tr('下一步', 'Next step')} · {preview(item['next'])}")
        print(f"  python3 tools/hub.py read {item['id']}")
