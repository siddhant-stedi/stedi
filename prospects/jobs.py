"""Source 2: hiring signal. Is the company hiring for payments / checkout work?

A startup posting "payments engineer" or "card issuing" is about to build
what Natural sells. Checks public ATS APIs (Ashby, Greenhouse, Lever).

  python3 -m prospects.jobs acme-ai other-co      # ATS slugs (usually the company name)
"""
import json, re, sys
from .net import fetch_json

PAY = re.compile(r"payment|checkout|card issu|billing|stripe|fintech|money movement|ledger", re.I)


def get(url):
    return fetch_json(url, 20)


def postings(slug):
    a = get(f"https://api.ashbyhq.com/posting-api/job-board/{slug}?includeCompensation=false")
    if a and a.get("jobs"):
        return [(j["title"], j.get("descriptionPlain", ""), j.get("jobUrl", "")) for j in a["jobs"]]
    g = get(f"https://boards-api.greenhouse.io/v1/boards/{slug}/jobs?content=true")
    if g and g.get("jobs"):
        return [(j["title"], j.get("content", ""), j.get("absolute_url", "")) for j in g["jobs"]]
    l = get(f"https://api.lever.co/v0/postings/{slug}?mode=json")
    if isinstance(l, list) and l:
        return [(j["text"], j.get("descriptionPlain", ""), j.get("hostedUrl", "")) for j in l]
    return []


def signal(slug):
    hits = [(t, u) for t, d, u in postings(slug) if PAY.search(t) or PAY.search(d or "")]
    return {"slug": slug, "hiring_payments": bool(hits), "evidence": hits[:3]}


if __name__ == "__main__":
    for s in sys.argv[1:]:
        print(json.dumps(signal(s)))
