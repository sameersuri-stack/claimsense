import json, random
from collections import Counter
from datetime import date, timedelta
from pathlib import Path

random.seed(42)
Path("data/policies").mkdir(parents=True, exist_ok=True)

CFG = {
    "auto": dict(p="AUTO", limit=100_000,
        covered="accidental collision, theft, fire and natural-disaster damage to the insured vehicle",
        ok=["the insured car was hit by another vehicle at a junction",
            "a tree fell on the parked insured car during a storm",
            "the insured car was stolen from outside the home"],
        excl=[("loss while driving under the influence of alcohol or drugs",
               ["the insured car crashed after the driver had been drinking at a party"]),
              ("loss during racing, speed trials or motor sports",
               ["the insured car was damaged in an unofficial street race"]),
              ("normal wear and tear or mechanical breakdown",
               ["the engine failed because of normal wear"])],
        fraud=["the car was hit, but each statement describes the accident differently and the same damage was claimed last year",
               "the car was reported stolen, but there is no police report and the same theft was claimed last year"]),
    "health": dict(p="HLT", limit=200_000,
        covered="hospitalisation, surgery and emergency care",
        ok=["was hospitalised for four days with a severe infection",
            "underwent emergency appendix surgery",
            "was admitted after a road accident for a fractured leg"],
        excl=[("cosmetic or aesthetic procedures", ["underwent a cosmetic nose-reshaping procedure"]),
              ("experimental or unproven treatments", ["received an experimental stem-cell therapy not approved by regulators"]),
              ("pre-existing conditions diagnosed before the policy start date",
               ["was treated for diabetes complications diagnosed three years before buying the policy"])],
        fraud=["was hospitalised, but the hospital has no record of the admission and the same bill was submitted twice",
               "submitted a bill whose dates do not match the discharge summary, and an identical claim exists from last year"]),
    "property": dict(p="PRP", limit=300_000,
        covered="fire, flood, storm and theft damage to the insured home and contents",
        ok=["a pipe burst and flooded the kitchen",
            "a fire damaged the living room wiring",
            "burglars broke in and stole electronics"],
        excl=[("intentional damage caused by the policyholder", ["the owner admitted breaking the cabinets deliberately"]),
              ("gradual damage such as rust, mold or termites",
               ["termite damage had spread slowly across the wooden floors over several years",
                "mold appeared from long-term damp and poor maintenance"])],
        fraud=["a theft was claimed, but there are no signs of forced entry and the same items were claimed last year",
               "the fire report and the claim describe different rooms, and the claimed items are not in the inventory"]),
}
NAMES = ["Rahul Mehta", "Priya Nair", "Arjun Rao", "Sneha Iyer", "Karan Shah",
         "Divya Menon", "Vikram Singh", "Ananya Das", "Rohan Gupta", "Meera Joshi"]

amt = lambda lo, hi: int(round(random.uniform(lo, hi), -2))
claims = []

for ctype, c in CFG.items():
    p, lim = c["p"], c["limit"]
    cl = {f"{p}-1.1": f"Covered: {c['covered']}."}
    for i, (t, _) in enumerate(c["excl"], 1):
        cl[f"{p}-2.{i}"] = f"Exclusion: {t}."
    cl[f"{p}-3.1"] = "The claim must be reported within 30 days of the incident. Later claims are rejected."
    cl[f"{p}-3.2"] = f"Claims above INR {lim:,} must be escalated to a senior adjuster."
    cl[f"{p}-4.1"] = ("Claims with fraud indicators (inconsistent statements, duplicate or prior "
                      "identical claims, missing records) must be escalated to the fraud unit.")
    text = f"# {ctype.title()} Insurance Policy\n\n" + "\n\n".join(f"**{k}** {v}" for k, v in cl.items())
    Path(f"data/policies/{ctype}_policy.md").write_text(text, encoding="utf-8")

    cases = []
    for ev in c["ok"]:
        for _ in range(2):
            cases.append(("approve", f"{p}-1.1", ev, amt(5_000, lim * 0.9), random.randint(1, 25)))
    for i, (_, evs) in enumerate(c["excl"], 1):
        for ev in evs:
            cases.append(("reject", f"{p}-2.{i}", ev, amt(10_000, lim * 0.8), random.randint(1, 20)))
    for ev in c["ok"][:2]:
        cases.append(("reject", f"{p}-3.1", ev, amt(10_000, lim * 0.8), random.randint(40, 120)))
    for ev in c["ok"]:
        cases.append(("escalate", f"{p}-3.2", ev, amt(lim * 1.2, lim * 4), random.randint(1, 20)))
    for ev in c["fraud"]:
        cases.append(("escalate", f"{p}-4.1", ev, amt(20_000, lim * 0.8), random.randint(1, 20)))

    for decision, clause, ev, amount, days in cases:
        cid = f"G-{len(claims) + 1:03d}"
        pol = f"POL-{p}-{random.randint(100, 999)}"
        incident = date(2026, 3, 1) + timedelta(days=random.randint(0, 120))
        reported = incident + timedelta(days=days)
        raw = (f"Claim {cid} under policy {pol}. {random.choice(NAMES)} reports that on "
               f"{incident} {ev}. The claim was reported to the insurer on {reported}. "
               f"Estimated cost: INR {amount:,}. Claim type: {ctype}.")
        claims.append(dict(id=cid, raw_text=raw, expected_decision=decision, expected_clause=clause))

with open("data/golden_claims.jsonl", "w", encoding="utf-8") as f:
    for r in claims:
        f.write(json.dumps(r) + "\n")

print(len(claims), "claims", dict(Counter(r["expected_decision"] for r in claims)))