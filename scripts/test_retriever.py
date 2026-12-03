from app.tools.policy_search import PolicyIndex

idx = PolicyIndex()
print(len(idx.chunks), "clauses indexed")

tests = [
    ("auto", "the car crashed after the driver had been drinking at a party"),
    ("property", "termite damage spread slowly over several years"),
    ("auto", "repair estimate is very high, over a million rupees"),
]
for ctype, q in tests:
    print("\nQ:", q)
    for r in idx.search(q, claim_type=ctype):
        print(" ", r["clause_id"], r["score"], r["text"][:70])