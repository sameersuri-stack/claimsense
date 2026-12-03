import json
from app.graph.claim_graph import build_graph

rows = {}
for line in open("data/golden_claims.jsonl", encoding="utf-8"):
    r = json.loads(line)
    rows[r["id"]] = r

graph = build_graph()
for cid in ("G-032", "G-041", "G-044"):
    try:
        d = graph.invoke({"raw_text": rows[cid]["raw_text"]})["decision"]
        print(cid, "expected:", rows[cid]["expected_decision"],
              "| got:", d.decision.value, d.policy_citations)
    except Exception as e:
        print(cid, "ERROR:", str(e)[:200])