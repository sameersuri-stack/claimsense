import json
from app.graph.claim_graph import build_graph

graph = build_graph()
rows = [json.loads(l) for l in open("data/golden_claims.jsonl", encoding="utf-8")]
for r in rows[::10]:
    d = graph.invoke({"raw_text": r["raw_text"]})["decision"]
    print(r["id"], "expected:", r["expected_decision"], r["expected_clause"],
          "| got:", d.decision.value, d.policy_citations)