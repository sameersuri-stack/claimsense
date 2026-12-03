import json
import time
from collections import Counter
from app.graph.claim_graph import build_graph

graph = build_graph()
rows = [json.loads(l) for l in open("data/golden_claims.jsonl", encoding="utf-8")]
results = []

for r in rows:
    t = time.time()
    try:
        d = graph.invoke({"raw_text": r["raw_text"]})["decision"]
        got, cites, err = d.decision.value, d.policy_citations, None
    except Exception as e:
        got, cites, err = "error", [], str(e)[:80]
    ok = got == r["expected_decision"]
    results.append({
        "id": r["id"], "expected": r["expected_decision"], "got": got,
        "expected_clause": r["expected_clause"], "citations": cites,
        "decision_ok": ok,
        "cite_hit": r["expected_clause"] in cites,
        "cite_exact": cites == [r["expected_clause"]],
        "latency_s": round(time.time() - t, 1), "error": err,
    })
    print(r["id"], "OK  " if ok else "MISS", r["expected_decision"], "->", got, cites)
    time.sleep(2)

n = len(results)
pct = lambda k: round(100 * sum(x[k] for x in results) / n, 1)
print("\n=== EVAL SUMMARY ===")
print("claims:", n, "| errors:", sum(1 for x in results if x["error"]))
print("decision accuracy %:", pct("decision_ok"))
print("citation hit %:", pct("cite_hit"), "| exact citation %:", pct("cite_exact"))
print("avg latency s:", round(sum(x["latency_s"] for x in results) / n, 1))
for dec in ("approve", "reject", "escalate"):
    sub = [x for x in results if x["expected"] == dec]
    print(f"  {dec}: {sum(x['decision_ok'] for x in sub)}/{len(sub)}")

with open("evals/results.json", "w", encoding="utf-8") as f:
    json.dump(results, f, indent=2)