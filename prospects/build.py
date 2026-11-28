"""Score verified payer gaps; write out/ranked.csv and the 2-page PDF.

  python3 -m prospects.build
"""
import csv, html, json, subprocess
from pathlib import Path
from .model import score, tier, disqualify

ROOT = Path(__file__).resolve().parent.parent
CHROME = "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
SEG = {"medicaid": "Medicaid plans and state programs", "medicare": "Medicare Advantage and dual plans",
       "commercial": "Commercial and Blue plans"}
STATS = {}
MISS = {"claim_status": "claim status (276/277)", "eligibility": "eligibility (270/271)"}


def segment(c):
    p = c.get("programs") or []
    if "MEDICAID" in p and not any(x in p for x in ("MEDICARE", "MEDICARE_ADVANTAGE")):
        return "medicaid"
    if any(x in p for x in ("MEDICARE", "MEDICARE_ADVANTAGE")):
        return "medicare"
    return "commercial"


def load():
    rows, seen = [], set()
    for f in sorted((ROOT / "data").glob("candidates*.jsonl")):
        for l in f.read_text().splitlines():
            if l.strip():
                c = json.loads(l)
                k = c["payer"].lower()
                if k not in seen:
                    seen.add(k); rows.append(c)
    over = json.loads((ROOT / "data/overrides.json").read_text())
    excl = json.loads((ROOT / "data/exclusions.json").read_text())
    keep, dropped = [], []
    for c in rows:
        c.update(over.get(c["payer"], {}))
        why = disqualify(c, excl)
        if why:
            dropped.append((c["payer"], why)); continue
        c["score"] = score(c); c["tier"] = tier(c["score"]); c["segment"] = segment(c)
        keep.append(c)
    keep.sort(key=lambda c: (-c["score"], -(c.get("members") or 0)))
    net = json.loads((ROOT / "data/network_summary.json").read_text())
    STATS.update(verified=len(rows), kept=len(keep), **net)
    return keep, dropped


def cut(t, n):
    t = (t or "").strip().rstrip(".")
    return t if len(t) <= n else t[:n].rsplit(" ", 1)[0].rstrip(",;:(") + "…"


def fmt_members(n):
    if not n:
        return "members n/a"
    return f"{n/1e6:.1f}M members" if n >= 1e6 else f"{round(n/1e3):,}K members"


def write_csv(keep):
    cols = ["tier", "score", "payer", "segment", "members", "members_note", "missing", "programs", "states", "parent_group",
            "offers_x12", "status_evidence", "sibling_supported", "edi_contact_public", "person", "title", "linkedin", "signals",
            "why_now", "first_note", "stedi_url", "sources"]
    with open(ROOT / "out/ranked.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=cols, extrasaction="ignore"); w.writeheader()
        for c in keep:
            w.writerow({**c, "missing": "; ".join(c.get("missing", [])), "programs": "; ".join(c.get("programs") or []),
                        "states": "; ".join(c.get("states") or []), "signals": "; ".join(c.get("signals") or []),
                        "sources": " ".join(c.get("sources", []))})


def render(keep, top=20):
    e = html.escape
    pick = keep[:top]
    order = sorted(pick, key=lambda c: (list(SEG).index(c["segment"]), -c["score"]))
    rows, last, n = [], None, 1
    for c in order:
        if c["segment"] != last:
            rows.append(f'<tr class="g"><td colspan="6">{e(SEG[c["segment"]])}</td></tr>'); last = c["segment"]
        gap = " + ".join(MISS[m] for m in c.get("missing", []))
        door = c.get("status_evidence") or ("sister plan supported on Stedi" if c.get("sibling_supported") else "")
        rows.append(
            f'<tr><td class="n">{n}</td><td><b>{e(c["person"])}</b><br><span class="m">{e(cut(c["title"], 38))}</span></td>'
            f'<td><b>{e(c["payer"])}</b><br><span class="m">{e(fmt_members(c.get("members")))} · {e(", ".join((c.get("states") or [])[:3]))}</span></td>'
            f'<td>Missing on Stedi: {e(gap)}<br><span class="st">Open door: {e(cut(door or "none found yet", 88))}</span></td>'
            f'<td class="q">{e(cut(c["first_note"], 175))}</td><td class="s">{c["tier"]}<br>{c["score"]}</td></tr>')
        n += 1
    page = ((ROOT / "prospects/template.html").read_text()
            .replace("{{ROWS}}", "".join(rows)).replace("{{N}}", str(len(pick)))
            .replace("{{PAYERS}}", f'{STATS["payers"]:,}').replace("{{NOSTATUS}}", f'{STATS["claims_no_status"]:,}')
            .replace("{{TOPA}}", str(sum(c["tier"] == "A" for c in pick))))
    (ROOT / "out/first30.html").write_text(page)
    subprocess.run([CHROME, "--headless=new", "--disable-gpu", "--no-pdf-header-footer",
                    f"--print-to-pdf={ROOT/'out/Stedi_First30Days.pdf'}", str(ROOT / "out/first30.html")],
                   check=True, capture_output=True)


if __name__ == "__main__":
    keep, dropped = load()
    write_csv(keep); render(keep)
    print(f"kept {len(keep)} (A={sum(c['tier']=='A' for c in keep)}, B={sum(c['tier']=='B' for c in keep)}), dropped {len(dropped)}")
    for n_, w in dropped:
        print(f"  dropped {n_}: {w}")
