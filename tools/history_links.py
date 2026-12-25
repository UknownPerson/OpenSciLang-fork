"""Provenance links, deliberately separate from the live evidence graph."""
from collections import defaultdict
import json
from pathlib import Path
import re

from lib import ROOT, CONFIG, tr

# Original, revision-pinned contribution URLs include the task slug. The
# transit audit predates contributions/ and is linked by its published DOI.
SOURCE = re.compile(r"https://github\.com/Ephemeral6/OpenSciLang/blob/[a-f0-9]{40}/"
                    r"(?:contributions/([a-z0-9-]+)/[^/]+\.json|audits/transit-metrics/zh\.md)")
DIRECT = {
    "transit-figure-9": "10.3390/axioms12040348",
    "planet-temperature-percent": "10.3390/galaxies12060086",
    "glacier-length-units": "10.5194/essd-12-3039-2020",
    "crab-pulses-swapped-columns": "10.3390/universe12070209",
    "five-specimen-average": "10.3390/ma15031002",
}
KINDS = {
    "citation": ("历史引用", "Historical citation"),
    "followup": ("历史后续研究", "Historical follow-up"),
    "review": ("历史复核", "Historical check"),
    "correction": ("历史更正", "Historical correction"),
}
MANIFEST = Path(__file__).with_name("history_links.json")


def original(x):
    if not x.hidden and x.problem in ("pool", "paper-check") and x.claim:
        return SOURCE.fullmatch(x.get("source"))


def document(x):
    """Compare full primary locators, never title, author or keyword similarity."""
    if x.problem == "paper-check":
        doi = DIRECT.get(x.id)
        if doi and doi in "\n".join(x.parts.values()):
            return "https://doi.org/" + doi
        return ""
    url = x.get("paper").rpartition(" | ")[2]
    return url.lower() if url.startswith("https://doi.org/") else url


class Index:
    def __init__(self, entries, links=None, root=ROOT):
        tasks, papers = defaultdict(list), defaultdict(list)
        self.groups, self.edges = [], []
        self.by_id = defaultdict(list)
        live = {}
        for xid, x in sorted(entries.items()):
            src = original(x)
            if not src:
                continue
            live[xid] = x
            if src[1]:
                tasks[src[1]].append(xid)
            key = document(x)
            if key:
                papers[key].append(xid)

        # A n-way group is one provenance fact, never n*(n-1) citations.
        for kind, groups in (("task", tasks), ("document", papers)):
            for key, members in sorted(groups.items()):
                if len(members) < 2:
                    continue
                group = {"kind": kind, "key": key, "ids": members}
                self.groups.append(group)
                for xid in members:
                    self.by_id[xid].append(group)

        if links is None:
            links = json.loads(MANIFEST.read_text(encoding="utf-8"))
        checked = {}
        seen = set()
        for edge in links:
            a, b = edge["source"], edge["target"]
            if a == b or edge["kind"] not in KINDS:
                raise ValueError("Invalid historical relationship")
            if a not in live or b not in live:
                continue  # do not surface either endpoint of a withdrawn link
            source = live[a]
            filename = edge.get("file")
            external = edge.get("external")
            if external and not re.fullmatch(
                    r"https://github\.com/Ephemeral6/OpenSciLang/(?:pull/[1-9][0-9]*|"
                    r"blob/[a-f0-9]{40}/tests/[a-z0-9_]+\.py#L[0-9]+-L[0-9]+)", external):
                raise ValueError("Unexpected evidence URL")
            if filename == a + ".md":
                path = source.path
                text = "\n".join(source.parts.values())
            elif filename in ("original.json", "revised.json", "original.md"):
                path = f"problems/{source.problem}/files/{a}/{filename}"
                if path not in checked:
                    f = root / path
                    checked[path] = (f.read_text(encoding="utf-8", errors="replace")
                                     if f.is_file() and not f.is_symlink() else "")
                text = checked[path]
            elif filename is None and external:
                path = None  # cited in the original PR description only
            else:
                raise ValueError("Unknown historical evidence file")
            if "ref" in edge and (type(edge["ref"]) is not int or edge["ref"] < 1):
                raise ValueError("Unexpected original PR number")
            if path and (not text or edge["match"] not in text):
                continue  # suppress links if evidence was withdrawn
            if (a, b) in seen:
                raise ValueError("Duplicate historical relationship")
            seen.add((a, b))
            uri = f"https://github.com/{CONFIG['repo']}/blob/main/{path}" if path else external
            edge = dict(edge, path=uri)
            self.edges.append(edge)
            self.by_id[a].append(edge)
            self.by_id[b].append(edge)

    def describe(self, xid):
        for item in self.by_id.get(xid, ()):
            if "ids" in item:
                label = tr("原任务相同", "Same original task") if item["kind"] == "task" else tr("主文献相同", "Same primary source")
                yield label, [k for k in item["ids"] if k != xid], item["key"]
            else:
                outward = item["source"] == xid
                direction = tr("指向", "to") if outward else tr("来自", "from")
                yield tr(*KINDS[item["kind"]]) + " " + direction, [item["target" if outward else "source"]], item["path"]


def caveat():
    return tr("历史关系用于追溯来源。同一任务或文献不代表相互引用。只有新提交的验证记录影响验证状态。",
              "Historical links document provenance. A shared task or paper implies no citation. Only new verification records affect verification status.")
