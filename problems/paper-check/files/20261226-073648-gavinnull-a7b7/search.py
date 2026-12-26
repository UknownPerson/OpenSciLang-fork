"""Independent completeness probes: Europe PMC full-text search and OpenAlex citing-work count/full-text search."""
import json, sys, time, urllib.parse, urllib.request

UA = {"User-Agent": "verification-script"}

def get(url):
    for i in range(4):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=60) as r:
                return json.loads(r.read())
        except Exception as e:
            print("  retry", i, e, file=sys.stderr)
            time.sleep(3)
    raise RuntimeError(url)

def epmc(q):
    url = ("https://www.ebi.ac.uk/europepmc/webservices/rest/search?format=json&pageSize=100&resultType=lite&query="
           + urllib.parse.quote(q))
    j = get(url)
    print(f"\nEPMC [{q}] hitCount={j['hitCount']}")
    for r in j["resultList"]["result"]:
        print("  ", r.get("pubYear"), r.get("pmcid"), r.get("doi"), (r.get("title") or "")[:90])

epmc("CITES:30347002_MED")
epmc('CITES:30347002_MED AND "13.08"')
epmc('"13.08%" AND "breast cancer" AND "Saudi"')
epmc('"13.08% of all" AND "breast cancer"')

def oa(filt):
    j = get("https://api.openalex.org/works?per-page=100&filter=" + filt)
    print(f"\nOpenAlex [{filt}] count={j['meta']['count']}")
    for w in j["results"]:
        print("  ", w.get("publication_year"), w.get("doi"), (w.get("display_name") or "")[:90])

oa("cites:W2898082362,fulltext.search:13.08")
j = get("https://api.openalex.org/works?per-page=1&filter=cites:W2898082362")
print("\nOpenAlex cites:W2898082362 count =", j["meta"]["count"])
