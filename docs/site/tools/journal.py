"""Build the Pages site and an offline edition from the same public records."""

import argparse
import base64
import csv
import hashlib
import json
import math
import re
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
SITE = ROOT / "docs/site"
SOURCE = SITE / "journal"
sys.path.insert(0, str(ROOT / "tools"))
import lib  # noqa: E402
from community.frontier import Frontier  # noqa: E402
from discovery.catalog import Catalog  # noqa: E402
from discovery.reviews import excerpt, original_result, review  # noqa: E402


def read(path):
    return path.read_text(encoding="utf-8")


def dump(value):
    return json.dumps(value, ensure_ascii=False, separators=(",", ":"), allow_nan=False)


def publication(catalog, x):
    """Public credit for this edition. A new reply is not automatically a check."""
    w = catalog.w
    if x.get("moved_by") or not catalog.current(x.id):
        return None
    if x.id == x.problem:
        return "topic" if x.id in catalog.topics else None
    if x.get("kind") == "未得到结论":
        return "attempt"
    if not x.claim:
        return "question"
    if original_result(w, x):
        return "result"
    target = w.entries.get(x.get("about"))
    if not target or not target.claim or not catalog.current(target.id) or not w.listed(target.problem):
        return None
    if not w.counts(x) or x not in w.valid_replies(target.id):
        return None
    if x.author == target.author:
        return "correction" if x.outcome in ("fails", "partly") else None
    return "check"


def records(root, w=None, catalog=None):
    """Use the same IDs, translations, statuses and visibility rules as the repository."""
    w = w or lib.world(root)
    if w.bad or w.twice:
        raise ValueError("Invalid or duplicate records")
    catalog = catalog or Catalog(w)
    for x in sorted(w.entries.values(), key=lambda item: (item.at, item.id)):
        if x.gone or x.notice or lib.archived(x.problem) or not w.listed(x.problem):
            continue
        text = read(root / x.path)
        translation = root / f"problems/{x.problem}/translations/{x.id}.zh.md"
        if translation.is_file():
            text = read(translation)
        body = re.sub(r"\A---\n.*?\n---\n", "", text, flags=re.S)
        body = re.sub(r"<!--.*?-->", "", body, flags=re.S).strip()
        extra = {}
        if x.id == x.problem and x.id in catalog.topics:
            extra["synthesis"] = review(catalog, x.id)
        kind = publication(catalog, x)
        if kind:
            extra["publication"] = kind
            if x.problem == "pool" and catalog.topic(x) != "pool":
                extra["displayTopic"] = catalog.topic(x)
            if kind == "attempt":
                extra["obstacle"] = excerpt(catalog.text(x, "limit"))
                extra["retry"] = excerpt(catalog.excerpt(x, "待解决"))
            if kind in ("result", "check", "attempt") and w.withdrawn_evidence(x.id):
                extra["withdrawnEvidence"] = True
        yield dict(
            id=x.id, problem=x.problem, title=x.name(), at=x.at, by=x.get("by"),
            by_id=x.by_id, ai=x.get("ai"), status=w.status(x.id),
            up=x.get("from") or None, uses=x.list("uses"), about=x.get("about") or None,
            **w.response_data(x), scope=x.scope(),
            files=[name for name, _ in lib.attached(x, root) if not name.endswith(".hidden")],
            body=re.sub(r"^# .+\n?", "", body).strip(), **extra,
        )


def wind_data(items, root=ROOT):
    """Use only the public derived tables. Never run research attachments."""
    rid = "qbo-igra-paired-days"
    record = next((r for r in items if r["id"] == rid and r["problem"] == "qbo-disruptions"), None)
    if not record or not {"november.csv", "profiles.csv"}.issubset(record["files"]):
        return None
    folder = root / "problems/qbo-disruptions/files" / rid

    def rows(name):
        with (folder / name).open(encoding="utf-8", newline="") as f:
            for row in csv.DictReader(f):
                if row["site"] == "SNM00048698":
                    yield row

    def speed(value):
        v = float(value)
        if not math.isfinite(v):
            raise ValueError("Invalid wind speed")
        return v

    # available45 can be populated even if the 30/50 hPa endpoints failed.
    samples = {}
    for r in rows("november.csv"):
        key = (r["date"], int(r["hour"]))
        if key in samples or r["complete"] not in ("0", "1"):
            raise ValueError("Invalid wind sample")
        samples[key] = speed(r["available45"]) if r["complete"] == "1" else None
    days = [[samples[f"2019-11-{day:02}", h] for h in (0, 12)] for day in range(1, 31)]
    if len(samples) != 60 or any(pair == [None, None] for pair in days):
        raise ValueError("Unexpected November coverage")

    # Keep the denominator, including months too sparse for the paired comparison.
    months = {}
    for r in rows("profiles.csv"):
        n = int(r["paired_days"])
        if r["month"] in months or not 0 <= n <= int(r["days"]) <= 31:
            raise ValueError("Invalid monthly coverage")
        months[r["month"]] = [r["month"], n, speed(r["u45"]), speed(r["paired_45"])] if n >= 15 else None
    calendar = [f"{y}-{m:02}" for y in range(1990, 2026) for m in range(1, 13)]
    if set(months) != set(calendar):
        raise ValueError("Unexpected wind study period")
    return dict(days=days, total=len(calendar), months=[months[m] for m in calendar if months[m]])


def ice_data():
    """Read the six ice-bearing MB-pol clusters. Never run attachment programs."""
    folder = ROOT / "problems/ice"
    table = read(folder / "translations/ice-baseline.zh.md")
    xyz, energy = {}, {}
    for line in table.splitlines():
        if re.match(r"^\| \d+ \|", line):
            parts = line.strip("|").split("|")
            energy[int(parts[0])] = [float(v.replace("−", "-")) for v in parts[1:5]]
    for n in (90, 123, 150, 175, 200, 293):
        path = folder / f"files/ice-baseline/mb-pol-n{n}-ice.xyz"
        atoms = [s.split() for s in read(path).splitlines()[2:]]
        if len(atoms) != n * 3 or any(len(a) != 4 or a[0] != "OHH"[i % 3] for i, a in enumerate(atoms)):
            raise ValueError(f"Unexpected atom list in {path.name}")
        xyz[n] = [[round(float(v), 5) for v in atom[1:]] for atom in atoms]
    if xyz.keys() != energy.keys() or any(len(row) != 4 for row in energy.values()):
        raise ValueError("Missing ice data")
    return xyz, energy


def examples():
    corpus = json.loads(read(ROOT / "problems/oracle-bones/data/corpus.json"))
    for piece, rows in corpus:
        for line, row in enumerate(rows, 1):
            for i, ch in enumerate(row):
                if ch == "叀":
                    for j in range(i + 2, min(len(row), i + 6)):
                        if row[j] == "用":
                            gap = row[i+1:j]
                            yield [piece, line, gap, any(v == "□" or v.startswith("[") for v in gap)]
                            break


def uri(data, mime):
    return "data:" + mime + ";base64," + base64.b64encode(data).decode("ascii")


def portable(html, css, js, data, images):
    """The embedded JSON is inert, including when an entry contains a closing script tag."""
    data = dict(data, art={k: uri(v, "image/webp") for k, v in images.items()},
                license=uri((ROOT / "LICENSE").read_bytes(), "text/plain"),
                notice=uri((ROOT / "NOTICE").read_bytes(), "text/plain"))
    payload = dump(data).replace("<", r"\u003c")
    if "</script" in js.lower() or "</style" in css.lower():
        raise ValueError("Embedded code contains an HTML end tag")
    digest = base64.b64encode(hashlib.sha256(js.encode()).digest()).decode("ascii")
    html = html.replace("script-src 'self'", f"script-src 'sha256-{digest}'")
    html = html.replace('<link rel="stylesheet" href="journal.css">', f"<style>{css}</style>")
    html = html.replace('<script defer src="journal.js"></script>', "")
    return html.replace("</body>", '<script type="application/json" id="edition">' + payload
                        + "</script>\n<script>" + js + "</script>\n</body>")


def build(out):
    lib.use("zh")
    sha = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT, text=True).strip()
    w = lib.world(ROOT)
    catalog = Catalog(w)
    items = list(records(ROOT, w, catalog))
    frontier = dict(sha=sha, **Frontier(catalog).public())
    built = datetime.now(timezone.utc).isoformat(timespec="minutes")
    xyz, energy = ice_data()
    data = dict(sha=sha, built=built, guide=read(ROOT / "docs/start.zh.md"), records=items,
                xyz=xyz, energy=energy, examples=list(examples()), wind=wind_data(items))
    images = {p.stem: p.read_bytes() for p in (SITE / "art/photo").glob("*.webp")}
    html, css, js = [read(SOURCE / name) for name in ("index.html", "journal.css", "journal.js")]
    # Serve the same bundle and CSP-protected code in both editions.
    css = "\n".join([css, read(SOURCE / "lab.css"), read(SOURCE / "profiles.css"), read(SOURCE / "frontier.css"),
                     read(SOURCE / "community.css")])
    modules = ("lab.js", "sky.js", "profiles.js", "tasks.js", "frontier.js", "community.js")
    js = "\n".join([read(SOURCE / name) for name in modules] + [js])
    site = out / "site"
    # Each build uses a new output directory, so previously hidden records cannot linger.
    if site.exists() and any(site.iterdir()):
        raise ValueError("Use an empty output directory for a new build")
    (site / "art").mkdir(parents=True)
    (site / "records").mkdir()
    for name, content in images.items():
        (site / f"art/{name}.webp").write_bytes(content)
    edition = portable(html, css, js, dict(data, frontier=frontier), images)
    (site / "frontier.json").write_text(dump(frontier), encoding="utf-8")
    (site / "version.json").write_text(dump(dict(sha=sha, built=built)), encoding="utf-8")
    (out / "OpenSciLang-Journal.html").write_text(edition, encoding="utf-8")
    # The web edition loads only the requested bodies, keeping the first page small.
    for r in items:
        doc = {key: r.pop(key) for key in ("body", "scope", "files")}
        (site / "records" / f"r-{r['id']}.json").write_text(dump(doc), encoding="utf-8")
    data["covers"] = sorted(images)
    for name, text in (("index.html", html), ("journal.css", css), ("journal.js", js),
                       ("research.json", dump(data))):
        (site / name).write_text(text, encoding="utf-8")
    print(f"{sha[:10]}  {len(items)} records  {site}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=ROOT / ".cache/journal")
    build(parser.parse_args().output)
