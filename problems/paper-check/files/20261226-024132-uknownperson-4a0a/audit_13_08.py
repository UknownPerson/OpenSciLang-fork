#!/usr/bin/env python3
"""Reproduce the citation audit for 13.08% in breast-cancer papers (2026-12-26).

Dependencies: Python 3.9+ standard library only.  The optional PDF step for the
2021 IJIRMS paper used pypdf 7.4.2; its quote is recorded in quotes.csv.

What it does
1. Lists works citing Alotaibi et al. (2018), PLoS One, doi:10.1371/journal.pone.0206148.
2. Downloads the Europe PMC full text (if a PMCID exists) and scans for "13.08".
3. Searches OpenAlex full text for "13.08%" inside direct and downstream citations.
4. Writes citing_works_scan.csv and prints a summary.

Run:
    python audit_13_08.py
The counts can change as OpenAlex/Europe PMC update; the record reports the
2026-12-26 run (114 citing works, 45 PMC full texts, 6 direct hits).
"""
import csv
import json
import os
import re
import sys
import time
import urllib.parse
import urllib.request

MAILTO = "research@example.org"
TARGET = "W2898082362"  # Alotaibi et al. 2018
UA = f"OpenSciLang-citation-audit/1.0 (mailto:{MAILTO})"
CACHE = "audit_cache"
OUT = "citing_works_scan.csv"


def fetch(url, timeout=60, tries=3):
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    last = None
    for i in range(tries):
        try:
            with urllib.request.urlopen(req, timeout=timeout) as r:
                return r.read()
        except Exception as e:  # network / 5xx
            last = e
            time.sleep(2 + 2 * i)
    raise last


def get_json(url):
    return json.loads(fetch(url, timeout=60).decode("utf-8"))


def openalex_citers(work_id):
    rows, cursor = [], "*"
    while True:
        params = {
            "filter": f"cites:{work_id}",
            "per-page": 200,
            "cursor": cursor,
            "select": "id,doi,title,publication_year,ids,has_fulltext,open_access",
        }
        d = get_json("https://api.openalex.org/works?" + urllib.parse.urlencode(params))
        rows.extend(d["results"])
        if not d["meta"].get("next_cursor"):
            return rows
        cursor = d["meta"]["next_cursor"]


def openalex_fulltext_hits(work_id, query="13.08%25"):
    params = {
        "filter": f"cites:{work_id},fulltext.search:{query}",
        "per-page": 100,
        "select": "id,doi,title,publication_year",
    }
    d = get_json("https://api.openalex.org/works?" + urllib.parse.urlencode(params))
    return d["results"]


def pmcid(work):
    v = work.get("ids", {}).get("pmcid")
    if not v:
        return None
    m = re.search(r"/(\d+)$", v)
    return "PMC" + m.group(1) if m else None


def fetch_pmc(pmc_id):
    os.makedirs(CACHE, exist_ok=True)
    path = os.path.join(CACHE, pmc_id + ".xml")
    if os.path.exists(path) and os.path.getsize(path) > 2000:
        return open(path, "rb").read()
    urls = [
        f"https://www.ebi.ac.uk/europepmc/webservices/rest/{pmc_id}/fullTextXML",
        "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi?"
        f"db=pmc&id={pmc_id[3:]}&retmode=xml",
    ]
    for url in urls:
        try:
            data = fetch(url, timeout=60, tries=2)
        except Exception:
            continue
        if len(data) > 2000 and b"<article" in data[:5000].lower():
            open(path, "wb").write(data)
            return data
    return None


def contexts(xml_bytes, needle="13.08"):
    text = xml_bytes.decode("utf-8", "replace")
    text = re.sub(r"<[^>]+>", " ", text)
    text = re.sub(r"\s+", " ", text)
    return [text[max(0, m.start() - 350):m.start() + 350] for m in re.finditer(needle, text)]


def main():
    works = openalex_citers(TARGET)
    print("direct citing works:", len(works))
    direct_hits = {w["id"].split("/")[-1] for w in openalex_fulltext_hits(TARGET)}
    print("OpenAlex fulltext hits among direct citers:", sorted(direct_hits))

    rows = []
    for w in works:
        pmc = pmcid(w)
        ctx = []
        if pmc:
            data = fetch_pmc(pmc)
            if data:
                ctx = contexts(data)
        wid = w["id"].split("/")[-1]
        rows.append({
            "openalex_id": wid,
            "year": w.get("publication_year"),
            "title": w.get("title"),
            "doi": w.get("doi"),
            "pmcid": pmc or "",
            "pmc_fulltext_checked": "yes" if pmc and (os.path.exists(os.path.join(CACHE, pmc + ".xml"))) else "no",
            "contains_13_08_pct": "yes" if ctx else "no",
            "openalex_fulltext_hit": "yes" if wid in direct_hits else "no",
            "context": " || ".join(ctx),
        })
        time.sleep(0.1)

    rows.sort(key=lambda x: (x["year"] or 0, x["title"] or ""))
    with open(OUT, "w", newline="", encoding="utf-8-sig") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)
    checked = sum(1 for r in rows if r["pmc_fulltext_checked"] == "yes")
    pmc_hits = sum(1 for r in rows if r["contains_13_08_pct"] == "yes")
    print(f"PMC full texts checked: {checked}; PMC hits: {pmc_hits}")
    print(f"Wrote {OUT}; {len(rows)} rows")

    # Downstream: papers that cite 2019 (W2981997235) or 2023 Cureus (W4386982320).
    for label, wid in [("2019 BMC", "W2981997235"), ("2023 Cureus", "W4386982320"),
                       ("2020 Molecules", "W3013087224"), ("2021 IJIRMS", "W4200475285"),
                       ("2024 SAGE", "W4395702377"), ("2025 IJBC", "W7114799206")]:
        try:
            hits = openalex_fulltext_hits(wid)
            print(f"downstream of {label}: {len(hits)}")
            for h in hits:
                print("  ", h.get("publication_year"), h.get("title"), h.get("doi"))
        except Exception as e:
            print("downstream error", label, e)
        time.sleep(2)


if __name__ == "__main__":
    sys.exit(main())
