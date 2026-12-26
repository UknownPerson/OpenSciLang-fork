"""Fetch Europe PMC full-text XML for given PMCIDs / DOIs and print 13.08 contexts plus cited refs."""
import json, re, sys, urllib.request, urllib.parse, pathlib, xml.etree.ElementTree as ET

OUT = pathlib.Path(sys.argv[1])
IDS = sys.argv[2:]
UA = {"User-Agent": "verification-script (mailto:none@example.org)"}

import time

def get(url, tries=4):
    for i in range(tries):
        try:
            req = urllib.request.Request(url, headers=UA)
            with urllib.request.urlopen(req, timeout=60) as r:
                return r.read()
        except Exception as e:
            print("   retry", i, url[:90], e, file=sys.stderr)
            time.sleep(3)
    raise RuntimeError("failed " + url)

def fulltext(pmc):
    try:
        return get(f"https://www.ebi.ac.uk/europepmc/webservices/rest/{pmc}/fullTextXML", 2)
    except RuntimeError:
        return get(f"https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi?db=pmc&id={pmc[3:]}&rettype=xml")

def resolve(x):
    if x.upper().startswith("PMC"):
        return x.upper()
    q = urllib.parse.quote(f'DOI:"{x}"')
    j = json.loads(get(f"https://www.ebi.ac.uk/europepmc/webservices/rest/search?query={q}&format=json&resultType=lite"))
    for r in j["resultList"]["result"]:
        if r.get("pmcid"):
            return r["pmcid"]
    return None

def text(el):
    return re.sub(r"\s+", " ", "".join(el.itertext())).strip()

for x in IDS:
    pmc = resolve(x)
    print("=" * 100)
    print(x, "->", pmc)
    if not pmc:
        continue
    f = OUT / f"{pmc}.xml"
    if not f.exists():
        f.write_bytes(fulltext(pmc))
    root = ET.fromstring(f.read_bytes())
    title = root.find(".//article-meta/title-group/article-title")
    print("TITLE:", text(title) if title is not None else "?")
    # map ref ids to labels/text
    refs = {}
    for ref in root.iter("ref"):
        lab = ref.find("label")
        refs[ref.get("id")] = ((text(lab) if lab is not None else ""), text(ref)[:220])
    for p in root.iter():
        if p.tag not in ("p", "td", "title", "abstract"):
            continue
        t = text(p)
        if "13.08" in t and p.tag != "abstract":
            for m in re.finditer(r"13\.08", t):
                print("  CTX:", t[max(0, m.start() - 400): m.end() + 300])
            xr = [e.get("rid") for e in p.iter("xref") if e.get("ref-type") == "bibr"]
            for rid in dict.fromkeys(" ".join(filter(None, xr)).split()):
                print("   REF", rid, refs.get(rid))
