"""Source 1: Stedi's own public Payer Network.

Reads every payer page listed in https://www.stedi.com/healthcare/network/sitemap.xml
(public, no API key), pulls the embedded payer record (transactionSupport,
programs, operating states, parent group) and caches it in .cache/payers/.
Then counts the gaps: payers where Stedi accepts claims but does not list
real-time eligibility (270/271) or claim status (276/277).

  python3 -m prospects.network            # crawl (polite, cached) + summary
  python3 -m prospects.network --summary  # summary from cache only
"""
import json, re, sys, time
from collections import Counter
from pathlib import Path
from .net import fetch

ROOT = Path(__file__).resolve().parent.parent
CACHE = ROOT / ".cache/payers"
SITEMAP = "https://www.stedi.com/healthcare/network/sitemap.xml"


def ids():
    xml = (fetch(SITEMAP, 60) or b"").decode()
    return re.findall(r"<loc>https://www\.stedi\.com/healthcare/network/([A-Z]{5})</loc>", xml)


def parse(html):
    s = html.replace('\\"', '"')
    i = s.find('{"payer":{"stediId"')
    if i < 0:
        return None
    return json.JSONDecoder().raw_decode(s, i)[0]["payer"]


def crawl(pause=0.2):
    CACHE.mkdir(parents=True, exist_ok=True)
    for sid in ids():
        f = CACHE / f"{sid}.json"
        if f.exists() and f.stat().st_size:
            continue
        b = fetch(f"https://www.stedi.com/healthcare/network/{sid}", 30)
        p = parse(b.decode("utf-8", "ignore")) if b else None
        if p:
            f.write_text(json.dumps(p))
        time.sleep(pause)


def load():
    out = []
    for f in sorted(CACHE.glob("*.json")):
        t = f.read_text().strip()
        if t:
            out.append(json.loads(t))
    return out


def ok(v):
    return v in ("SUPPORTED", "ENROLLMENT_REQUIRED")


def summary(rows):
    ts = lambda p, k: (p.get("transactionSupport") or {}).get(k)
    claims = [p for p in rows if ok(ts(p, "professionalClaimSubmission")) or ok(ts(p, "institutionalClaimSubmission"))]
    s = {
        "payers": len(rows),
        "claims": len(claims),
        "eligibility": sum(ok(ts(p, "eligibilityCheck")) for p in rows),
        "claim_status": sum(ok(ts(p, "claimStatus")) for p in rows),
        "era": sum(ok(ts(p, "claimPayment")) for p in rows),
        "claims_no_status": sum(not ok(ts(p, "claimStatus")) for p in claims),
        "claims_no_elig": sum(not ok(ts(p, "eligibilityCheck")) for p in claims),
        "claims_no_either": sum(not ok(ts(p, "claimStatus")) and not ok(ts(p, "eligibilityCheck")) for p in claims),
        "by_program_no_status": dict(Counter(pr for p in claims if not ok(ts(p, "claimStatus")) for pr in (p.get("programs") or ["COMMERCIAL/OTHER"]))),
    }
    return s


if __name__ == "__main__":
    if "--summary" not in sys.argv:
        crawl()
    rows = load()
    s = summary(rows)
    (ROOT / "data/network_summary.json").write_text(json.dumps(s, indent=1))
    print(json.dumps(s, indent=1))
