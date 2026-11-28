# stedi-prospects

Which payer routes should [Stedi](https://www.stedi.com) build next? A small, rerunnable model built for my application to Stedi's Payer Strategy & Operations team (Siddhant Tiwary, [siddhanttiwary.com](https://siddhanttiwary.com)).

## The idea first

**A claim you can send but can't check gets chased by phone, and both sides pay for the call.** CAQH's 2024 Index prices a manual medical claim status inquiry at $18.18 (plan $4.38 + provider $13.80) against $3.68 electronic, and a phone status call takes provider staff 25 minutes, the longest task CAQH measures.

Stedi's own public Payer Network shows where that gap sits. I read all 3,517 payer pages on stedi.com/healthcare/network on 2026-11-28: **3,045 payers take claims through Stedi, but only 581 list real-time claim status (276/277) and 1,162 list eligibility (270/271). 2,557 take claims with no claim status.**

**The test:** Stedi already takes this payer's claims. Which real-time checks are missing, and how many members sit behind it?

Why that test works:
1. **The gap is where the cost is.** Phone status and eligibility cost 5-6x the electronic version (CAQH 2024: $18.18 vs $3.68; $12.95 vs $2.04).
2. **Both sides save, so payers say yes.** The plan's own cost drops $4.34 per status inquiry and per eligibility check that moves off the phone.
3. **A route is a fixed cost every customer shares.** One connection closes the gap for every Stedi customer at once, so build where members (and claims) are densest.
4. **The door is often already open.** Many payers already publish a 276/277 companion guide or run claim status through a vendor; the work is trading-partner setup, not asking a payer to build.

## The model (out of 100, `prospects/model.py`)

| Factor | Points |
|---|---|
| Members: 1M+ 25, 250K+ 18, 50K+ 10 | 25 |
| Gap on Stedi's network: claim status 20, eligibility 10 | 30 |
| Payer already offers the missing X12 transaction (companion guide, EDI page, vendor) | 15 |
| Program: Medicaid or Medicare Advantage 10, Medicare 6, commercial 4 | 10 |
| Sister plan in the same parent group already supported on Stedi | 10 |
| Why now: new contract, system migration, redetermination, outage | 5 |
| Public EDI or trading-partner contact | 5 |

A = 75+, B = 60-74. Disqualified: payers owned by a rival clearinghouse (UnitedHealthcare via Optum), payers whose only EDI gateway is a rival clearinghouse, closed plans, rows without a named decision-maker or source.

## Results (2026-11-28)

3,517 payer pages read, 22 large gaps researched by hand, 18 ranked, 2 tier A, 5 tier B.

| # | Payer | Person | Members | Missing on Stedi | Payer side | Fit |
|---|---|---|---|---|---|---|
| 1 | Virginia Medicaid (DMAS) | Steve Ford (Agency Director, DMAS) | 1.80M | claim status | X12 offered | A 75 |
| 2 | IEHP | Jarrod McNaughton (Chief Executive Officer) | 1.40M | claim status | X12 offered | A 75 |
| 3 | HealthPartners | Megan Remark (EVP, Chief Operating Officer (CEO: Andrea M. ) | 1.60M | claim status | X12 offered | B 71 |
| 4 | Alameda Alliance for Health | Sasi Karaiyan (Chief Information Officer & Chief Security Of) | 0.40M | claim status | X12 offered | B 68 |
| 5 | Vaya Partners (Vaya Health) | Tracy Hayes (Area Director and CEO, Vaya Partners (Libby M) | 0.23M | claim status | X12 offered | B 65 |
| 6 | CenCal Health | Darin Moore (Chief Information Officer) | 0.22M | claim status | X12 offered | B 60 |
| 7 | Gold Coast Health Plan | Alan Torres (Chief Information and System Modernization Of) | 0.22M | claim status; eligibility | not found | B 60 |
| 8 | Alaska Medicaid | Heidi Hedberg (Commissioner, Alaska Department of Health (Me) | n/a | claim status | X12 offered | C 59 |
| 9 | SCAN Health Plan | Vinay Kulkarni (Chief Information Officer) | 0.46M | claim status | portal only | C 58 |
| 10 | Medi-Cal (DHCS) | Michelle Baass (Director, California Department of Health Car) | 14.00M | claim status | not found | C 55 |
| 11 | Health Alliance Plan (HAP) | Margaret Anderson (President, HAP (named 2025)) | 0.52M | claim status | portal only | C 53 |
| 12 | Kern Family Health Care | Cesar Delgado (Chief Information Officer) | 0.40M | claim status | not found | C 53 |
| 13 | Alignment Health Plan | John Kao (Chairman and CEO) | 0.30M | claim status | portal only | C 49 |
| 14 | El Paso Health STAR Medicaid | Carol Smallwood (President and CEO (CIO: Sharon Perkins, Chief) | n/a | claim status; eligibility | not found | C 44 |
| 15 | Presbyterian Health Plan | Heather Thiltgen (President, Presbyterian Health Plan (effectiv) | n/a | claim status | portal only | C 44 |
| 16 | Neighborhood Health Plan of RI | Peter Marino (President and CEO) | n/a | claim status | portal only | C 39 |
| 17 | Oklahoma Medicaid (SoonerCare) | Clay Bullard (Cabinet Secretary of Health and Mental Health) | n/a | claim status | not found | C 34 |
| 18 | Hawaii Medicaid (Med-QUEST) | Judy Mohr Peterson (Med-QUEST Division Administrator (per DHS rel) | n/a | claim status | not found | C 34 |

Dropped: Texas Medicaid Acute (TMHP publishes a 276/277 guide and Stedi already lists status for Texas CHIP, but I could not verify a named decision-maker), Texas Children's Health Plan (no named leader on its site), MDwise (left Indiana Medicaid 2026-01-01), The Health Plan of West Virginia (its exclusive EDI gateway is Change Healthcare).

Full rows with evidence, first notes and sources: [`out/ranked.csv`](out/ranked.csv). Two-page summary: [`out/Stedi_First30Days.pdf`](out/Stedi_First30Days.pdf).

**Honest caveats:**
- The public network page is a snapshot of what Stedi lists, not Stedi's internal routes; a missing transaction may already be in flight (Stedi says it has "hundreds of new direct payer connections in flight").
- Member counts are each payer's own public figure (dates in `members_note`); Medi-Cal's 14M is all of Medi-Cal, not fee-for-service alone. Real priority should use Stedi's claim volume by payer ID, which is week-one step one.
- "Portal only" means the payer shows claim status in its own web portal; I found no 276/277 for it, which is "not found", not proof it doesn't exist.
- Web search ran out mid-research, so several rows were verified from the payers' own sites only; nulls are left null.
- Nothing has been sent to anyone.

## Pipeline

```
RESEARCH-BRIEF.md                    what each research pass verifies, field by field
python3 -m prospects.network         crawl Stedi's public payer pages (cached in .cache/), write data/network_summary.json
data/candidates_payers.jsonl         one verified row per payer, with sources
data/exclusions.json, overrides.json judgment calls
python3 -m prospects.build           -> out/ranked.csv, out/Stedi_First30Days.pdf
```

Sources for the CAQH figures: https://www.caqh.org/hubfs/Index/2024%20Index%20Report/CAQH_IndexReport_2024_FINAL.pdf (cost tables p.50-51; claim status section p.33).
