"""The Paper checks topic's local, DOI-indexed candidate catalogue."""
from collections import Counter, defaultdict
import gzip
import hashlib
import json
from pathlib import Path
import random
import re
import secrets
from urllib.parse import unquote

import bibliography
from lib import CONFIG, UNVERIFIED, tr, word

DATA = Path(__file__).resolve().parents[1] / "data"
SNAPSHOT = "c41ca6ae70d0bf0714f6cf7dd6721846ba874faa876e67aa488c76e8e5ebb610"
FIELDS = {"数学物理": "Mathematical physics", "流体力学": "Fluid mechanics", "天体物理": "Astrophysics",
          "凝聚态物理": "Condensed matter", "材料科学": "Materials science", "能源科学": "Energy science",
          "地球与气候": "Earth and climate", "非线性系统": "Nonlinear systems"}
TRACKS = {
    "wave": "Wave equation", "heat": "Heat equation", "ns": "Navier–Stokes equations",
    "schrodinger": "Schrödinger equation", "maxwell": "Maxwell equations", "diffusion": "Diffusion",
    "boltzmann": "Lattice Boltzmann", "oscillator": "Oscillators", "fracture": "Fracture mechanics",
    "turbulence": "Turbulence", "convection": "Natural convection", "porous": "Porous media",
    "elastic": "Elastic modulus", "conductivity": "Thermal conductivity", "superconductivity": "Superconductivity",
    "graphene": "Graphene", "perovskite": "Perovskite photovoltaics", "ferro": "Ferroelectricity",
    "thermoelectric": "Thermoelectric transport", "phonon": "Phonons", "blackhole": "Black holes",
    "gravity": "Gravitational waves", "dark": "Dark matter", "galaxy": "Galaxy formation",
    "exoplanet": "Exoplanets", "pulsar": "Pulsars", "lensing": "Gravitational lensing",
    "solar": "Solar wind", "sea": "Sea level", "glacier": "Glaciers", "moisture": "Soil moisture",
    "rain": "Precipitation", "evap": "Evapotranspiration", "aerosol": "Aerosol optical depth",
    "quake": "Ground motion", "ocean": "Sea surface temperature", "turbine": "Wind turbines",
    "photovoltaic": "Photovoltaics", "battery": "Lithium-ion batteries", "storage": "Heat storage",
    "entropy": "Entanglement entropy", "chaos": "Chaos", "bifurcation": "Bifurcations",
    "fluid": "Fluid dynamics", "shallow": "Shallow water", "acoustic": "Acoustics",
    "crystal": "Photonic crystals", "magnetic": "Magnetic anisotropy", "cloud": "Cloud radiation",
    "stellar": "Stellar evolution",
}
DOI = r"10\.[0-9]{4,9}/[-a-z0-9._;()/:]+"
ARXIV = r"[0-9]{4}\.[0-9]{4,5}(?:v[1-9][0-9]*)?"
LINKS = re.compile(r"https?://(?:(?:dx\.)?doi\.org/|arxiv\.org/(?:abs|pdf)/|pmc\.ncbi\.nlm\.nih\.gov/articles/PMC)[^\s<>\]，。；]+", re.I)


def identifier(value):
    """Return a canonical public identifier, without fetching or following URLs."""
    value = value.strip().lower()
    if value.startswith(("http://", "https://")):
        value = value.split("#", 1)[0].split("?", 1)[0]
    value = unquote(value)
    doi = re.sub(r"^(?:doi:\s*|https?://(?:dx\.)?doi\.org/)", "", value)
    if len(doi) <= 255 and re.fullmatch(DOI, doi):
        return doi
    match = re.fullmatch(r"(?:arxiv:\s*|https?://arxiv\.org/(?:abs|pdf)/)?(" + ARXIV + r")(?:\.pdf)?", value)
    if match:
        return "arxiv:" + match[1]
    match = re.fullmatch(r"(?:https?://pmc\.ncbi\.nlm\.nih\.gov/articles/)?(pmc[0-9]+)/?", value)
    if match:
        return match[1].upper()
    raise ValueError(tr("请输入任务编号、DOI、PMC 或 arXiv 编号", "Expected a task ID, DOI, PMC or arXiv ID"))


def import_list(path):
    """Read identifiers only. Ignore user notes, author fields and local paths."""
    with Path(path).open("rb") as stream:
        data = stream.read(2_097_153)
    if len(data) > 2_097_152:
        raise ValueError(tr("文献列表最多 2 MiB", "Reading list exceeds 2 MiB"))
    text = data.decode("utf-8-sig")
    suffix = Path(path).suffix.lower()
    if suffix == ".ris":
        rows = bibliography.ris(text)
    elif suffix in (".bib", ".bibtex"):
        rows = bibliography.bibtex(text)
    else:
        rows = [line.strip() for line in text.splitlines() if line.strip()]
    ids, invalid, duplicates = {}, 0, 0
    for value in rows:
        try:
            key = identifier(value)
        except ValueError:
            invalid += 1
            continue
        duplicates += key in ids
        ids[key] = None
    if not ids:
        raise ValueError(tr("列表中无有效标识符", "No valid identifiers in the list"))
    return list(ids), dict(invalid=invalid, duplicates=duplicates)


def record_keys(x):
    """Use the declared primary paper, otherwise direct paper-check links."""
    paper = x.get("paper")
    if paper:
        links = [paper.rpartition(" | ")[2]]
    elif x.problem == "paper-check":
        links = LINKS.findall("\n".join(x.parts.values()))
    else:
        return
    for url in links:
        url = url.rstrip(".,;")
        while url.endswith(")") and url.count(")") > url.count("("):
            url = url[:-1]
        try:
            yield identifier(url)
        except ValueError:
            continue


def checks_by_target(w, records):
    """One current version per original claim. Replies never become new targets."""
    targets = {}
    for x in records:
        if not x.claim or x.hidden or x.get("about"):
            continue
        current = w.entries[w.latest(x.id)]
        if current.hidden or not current.claim:
            continue
        others = [r for r in w.valid_replies(current.id)
                  if r.get("by").lower() != current.get("by").lower() and w.latest(r.id) == r.id]
        targets[current.id] = current, others
    return targets


def pending(w, a):
    if a.query or a.status != "all" or a.include_flagged or any(
            k is not None for k in (a.field, a.track, a.year, a.role, a.reading_list, a.seed)):
        raise ValueError(tr("待复核队列只支持 --reviewer、--limit、--offset、--json",
                            "The review queue accepts only --reviewer, --limit, --offset and --json"))
    records = (w.entries[k] for k in w.topic_records("paper-check") if k != "paper-check")
    rows = []
    for xid, (x, replies) in sorted(checks_by_target(w, records).items()):
        if replies or (a.reviewer and x.get("by").lower() == a.reviewer.lower()):
            continue
        # Multiple records can address one source. Keep all IDs and source keys.
        keys = list(dict.fromkeys(record_keys(x)))
        rows.append(dict(record=xid, sources=keys))
    page = rows[a.offset:a.offset + a.limit]
    if a.json:
        print(json.dumps(dict(total=len(rows), items=page), ensure_ascii=False, indent=2))
        return
    print(tr(f"待独立复核 {len(rows)} 条", f"{len(rows)} records awaiting independent checks"))
    for row in page:
        print(row["record"], " ".join(row["sources"]) or "—")
    print(tr("给独立读者只发送论文标识符。先保存首答，再按记录编号比较。",
             "Give readers only the paper identifiers. Save first answers before comparing by record ID."))


def related(w):
    records = defaultdict(list)
    for x in w.entries.values():
        if x.hidden or not x.claim or w.latest(x.id) != x.id:
            continue
        for key in sorted(set(record_keys(x))):
            records[key].append(x)
    return records


def summary(w, x):
    return dict(id=x.id, title=x.name(), by=x.get("by"), status=word(w.status(x.id)),
                url=f"https://github.com/{CONFIG['repo']}/blob/main/{x.path}")


class Catalog:
    def __init__(self, w):
        raw = gzip.decompress((DATA / "atlas.json.gz").read_bytes())
        if hashlib.sha256(raw).hexdigest() != SNAPSHOT:
            raise ValueError(tr("论文库快照校验失败", "Paper snapshot checksum mismatch"))
        data = json.loads(raw)
        self.tracks = {x["id"]: x for x in data["tracks"]}
        self.flags = json.loads((DATA / "atlas-flags.json").read_bytes())
        self.sources = {x["id"]: x for x in data["sources"]}
        self.tasks = {x["id"]: x for x in data["tasks"]}
        self.by_key = {identifier(self.sources[t["source"]]["url"]): t for t in self.tasks.values()}
        self.world = w
        self.records = related(w) if w else {}

    def lookup(self, value):
        if value in self.tasks:
            return identifier(self.sources[self.tasks[value]["source"]]["url"])
        return identifier(value)

    def source(self, key):
        task = self.by_key.get(key)
        if task:
            return self.sources[task["source"]]
        url = "https://arxiv.org/abs/" + key[6:] if key.startswith("arxiv:") else "https://doi.org/" + key
        if key.startswith("PMC"):
            url = "https://pmc.ncbi.nlm.nih.gov/articles/" + key + "/"
        return dict(title=key, url=url, version="unspecified", year=None)

    def info(self, key):
        task = self.by_key.get(key, {})
        source = self.source(key)
        track = task.get("track")
        topic = self.tracks.get(track, {})
        refs = self.records.get(key, [])
        return dict(id=task.get("id", key), key=key, title=source["title"], url=source["url"],
                    year=source["year"], version=source["version"], track=track, field=topic.get("field"),
                    role=task.get("role"), flag=self.flags.get(task.get("id"), {}).get("flag"),
                    records=len(refs), unverified=sum(self.world.mark(x.id) == UNVERIFIED for x in refs))

    def details(self, key):
        item = self.info(key)
        task = self.by_key.get(key)
        if task:
            item["question"] = task.get("question", self.tracks[task["track"]]["question"])
            item["brief"] = task["brief"]
            if "compare" in task:
                item["comparison"] = self.sources[task["compare"]]["url"]
        item["related"] = [summary(self.world, x) for x in self.records.get(key, [])]
        return item

    def select(self, args):
        imported = None
        keys = self.by_key
        if args.reading_list:
            keys, imported = import_list(args.reading_list)
        if args.year:
            if not re.fullmatch(r"[0-9]{4}(-[0-9]{4})?", args.year):
                raise ValueError(tr("年份应为 YYYY 或 YYYY-YYYY", "Use YYYY or YYYY-YYYY"))
            first, last = int(args.year[:4]), int(args.year[-4:])
            if first > last:
                raise ValueError(tr("年份顺序错误", "Reversed year range"))
        sampling = getattr(args, "step", None) == "start" or getattr(args, "random", None) is not None
        selected = []
        for key in keys:
            row = self.info(key)
            tid, field = row["track"], row["field"]
            topic = self.tracks.get(tid, {})
            names = (tid, topic.get("title"), TRACKS.get(tid))
            if args.track and args.track.casefold() not in [s.casefold() for s in names if s]:
                continue
            if args.field and args.field.casefold() not in [s.casefold() for s in (field, FIELDS.get(field)) if s]:
                continue
            if args.role and args.role != row["role"]:
                continue
            if args.year and not (first <= (row["year"] or 0) <= last):
                continue
            if sampling and row["flag"] and not args.include_flagged:
                continue
            if (args.status == "new" and row["records"]) or (args.status == "studied" and not row["records"]):
                continue
            if args.status == "unverified" and not row["unverified"]:
                continue
            if args.query:
                text = " ".join(s for s in (*names, field, FIELDS.get(field), row["title"], key, row["id"],
                                             self.by_key.get(key, {}).get("title")) if s).casefold()
                if not all(word in text for word in args.query.casefold().split()):
                    continue
            selected.append(key)
        return selected, imported


def filters(parser):
    parser.add_argument("--field")
    parser.add_argument("--track")
    parser.add_argument("--year", help="YYYY / YYYY-YYYY")
    parser.add_argument("--role", choices=("modeler", "reader", "critic", "composer", "prover"))
    parser.add_argument("--status", choices=("all", "new", "studied", "unverified"), default="all")
    parser.add_argument("--list", dest="reading_list", metavar="FILE", help="UTF-8 / RIS / BibTeX")
    parser.add_argument("--include-flagged", action="store_true",
                        help=tr("抽样时也纳入社论及主题不符的条目", "Include editorials and topic mismatches when sampling"))
    parser.add_argument("--seed")


def draw(keys, n, seed):
    if not 1 <= n <= len(keys):
        raise ValueError(tr(f"匹配 {len(keys)} 篇，无法抽取 {n} 篇", f"Cannot draw {n} from {len(keys)} matches"))
    # The same seed and filtered set give the same sample, irrespective of list order.
    seed = seed if seed is not None else secrets.token_hex(8)
    return random.Random(str(seed)).sample(sorted(keys), n), seed


def configure(parser):
    parser.add_argument("query", nargs="?", default="")
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--show", metavar="ID")
    mode.add_argument("--tracks", action="store_true")
    mode.add_argument("--pending", action="store_true", help=tr("按记录列出待独立复核的原始研究", "List records awaiting independent checks"))
    parser.add_argument("--reviewer", help=tr("从待复核队列排除该作者的研究", "Exclude this author's records from the queue"))
    mode.add_argument("--random", metavar="N", type=int)
    parser.add_argument("--limit", type=int, default=10)
    parser.add_argument("--offset", type=int, default=0)
    parser.add_argument("--json", action="store_true")
    filters(parser)


def run(a):
    from lib import world
    if a.offset < 0 or not 1 <= a.limit <= 1000:
        raise ValueError(tr("偏移量须非负，每页 1 至 1000 项", "Use a nonnegative offset and limit of 1 to 1000"))
    if a.pending:
        return pending(world(), a)
    if a.reviewer is not None:
        raise ValueError(tr("--reviewer 需要 --pending", "--reviewer requires --pending"))
    cat = Catalog(world())
    if (a.show or a.tracks) and a.seed is not None:
        raise ValueError(tr("--seed 用于随机抽取", "--seed requires --random"))
    if a.show:
        item = cat.details(cat.lookup(a.show))
        if a.json:
            print(json.dumps(item, ensure_ascii=False, indent=2))
            return
        print(item["title"], item["url"], item["id"], item["year"] or "", item["flag"] or "", sep="\n")
        if "brief" in item:
            print(tr("原任务建议，仅供参考，先查原文", "Original task suggestion in Chinese. Check the paper first."))
            print(item["question"], item["brief"], item.get("comparison", ""), sep="\n")
        for match in item["related"]:
            print(f"{match['title']} [{match['id']}] · {match['status']} · {match['by']}\n{match['url']}")
        return
    keys, imported = cat.select(a)
    seed = None
    if a.tracks:
        counts = Counter(cat.by_key[k]["track"] for k in keys if k in cat.by_key)
        rows = [dict(track=t, field=tr(v["field"], FIELDS[v["field"]]),
                     name=tr(v["title"], TRACKS[t]), count=counts[t]) for t, v in cat.tracks.items() if counts[t]]
    else:
        if a.random is not None:
            keys_out, seed = draw(keys, a.random, a.seed)
        else:
            if a.seed is not None:
                raise ValueError(tr("--seed 用于随机抽取", "--seed requires --random"))
            keys_out = keys[a.offset:a.offset + a.limit]
        rows = [cat.info(k) for k in keys_out]
    result = dict(total=len(keys), items=rows, seed=seed, imported=imported, snapshot=SNAPSHOT)
    if a.json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
        return
    print(tr(f"论文复核 · 匹配 {len(keys)} 篇", f"Paper checks · {len(keys)} matches"))
    if imported:
        print(tr("无效及重复条目", "Invalid and duplicate items"), imported["invalid"], imported["duplicates"])
    if seed is not None:
        print(tr("抽样种子", "Seed"), seed)
    for row in rows:
        if a.tracks:
            print(f"{row['track']}  {row['field']} / {row['name']}  {row['count']}")
        else:
            print(f"[{row['id']}] {row['year'] or ''}  {row['title']}\n  {row['url']}  "
                  + tr(f"关联 {row['records']} 条，待验证 {row['unverified']} 条",
                       f"{row['records']} related, {row['unverified']} unverified") + "  " + (row["flag"] or ""))
    print(tr("盲读请用", "For a blind reading use"), "python3 tools/hub.py blind start ID")
