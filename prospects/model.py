"""The route model: which missing payer routes Stedi should build next.

THESIS: A claim you can send but can't check gets chased by phone, and both
sides pay for the call. CAQH's 2024 Index prices a manual medical claim status
inquiry at $18.18 (plan $4.38 + provider $13.80) vs $3.68 electronic, and a
phone status call takes providers 25 minutes. So the routes worth building
next are the big payers where Stedi already carries claims but does not list
real-time claim status (276/277) or eligibility (270/271).

TEST:   "Stedi takes this payer's claims today: which real-time checks are
         missing, and how many members sit behind it?"

Why (economics, not vibes):
 1. The gap is where the cost is. Status and eligibility done by phone cost
    5-6x the electronic version (CAQH 2024: $18.18 vs $3.68; $12.95 vs $2.04).
 2. Both sides save, so the payer has a reason to say yes. The plan's own cost
    falls $4.34 per status inquiry and $4.34 per eligibility check when the
    call becomes a transaction.
 3. A route is a fixed cost shared by every customer. One connection to a big
    payer closes the gap for all of Stedi's customers at once, so build where
    members (and therefore claims) are densest.
 4. The door is often already open. If the payer offers 276/277 or 270/271
    electronically to someone (its own portal, a companion guide, a sister
    plan in the same parent group that Stedi already supports), the work is a
    trading-partner setup, not persuading a payer to build something new.

Rows: data/candidates_*.jsonl, one per payer. Fields:
  payer, stedi_id, stedi_url, programs, states, parent_group,
  members (number, best public figure, or null), members_note,
  missing ("claim_status" and/or "eligibility"), stedi_support (dict from Stedi's page),
  offers_x12               true if the payer's own pages show X12 276/277 (or 270/271)
                           is available electronically (companion guide, EDI page, vendor)
  status_evidence          the quote behind that, or the portal-only line, or ""
  edi_contact_public       URL of a public EDI / trading-partner page
  exclusive_gateway, closed   disqualifiers when sourced
  sibling_supported        true if a plan in the same parent group already has the
                           missing transaction on Stedi's network
  person, title, linkedin, signals (new_contract | system_migration | redetermination |
  outage), why_now, first_note, sources
"""

MEMBERS = ((1_000_000, 25), (250_000, 18), (50_000, 10))
GAP = {"claim_status": 20, "eligibility": 10}
OFFERS = 15
GOV = {"MEDICAID": 10, "MEDICARE_ADVANTAGE": 10, "MEDICARE": 6, "COMMERCIAL": 4}
SIBLING = 10
SIGNAL = 5
DOOR = 5


def pts_members(n):
    if not n:
        return 4
    for floor, p in MEMBERS:
        if n >= floor:
            return p
    return 4


def score(c):
    s = pts_members(c.get("members"))
    s += sum(GAP.get(m, 0) for m in c.get("missing", []))
    s += OFFERS if c.get("offers_x12") else 0
    s += max([GOV.get(p, 0) for p in c.get("programs") or []] or [0])
    s += SIBLING if c.get("sibling_supported") else 0
    s += SIGNAL if c.get("signals") else 0
    s += DOOR if c.get("edi_contact_public") else 0
    return min(100, s)


def tier(p):
    return "A" if p >= 75 else "B" if p >= 60 else "C"


def disqualify(c, excl):
    n = c.get("payer", "").lower()
    for g, names in excl.items():
        if g.startswith("_"):
            continue
        if any(x.lower() == n for x in names):
            return f"excluded: {g}"
    if not c.get("missing"):
        return "no gap: Stedi already lists eligibility and claim status"
    if c.get("closed"):
        return c["closed"]
    if c.get("exclusive_gateway"):
        return "exclusive gateway is a rival clearinghouse: " + c["exclusive_gateway"]
    if c.get("status_evidence") == "NONE":
        return "payer offers no electronic version to anyone"
    if not c.get("sources"):
        return "no source"
    if not c.get("person"):
        return "no named decision-maker"
    return ""
