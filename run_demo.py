from app.graph.claim_graph import build_graph

text = """Claim C-1001 under policy POL-778. Rahul Mehta reports that on
2026-11-18 his car was hit in a parking lot. Repair estimate is 42000.
Claim type: auto."""

result = build_graph().invoke({"raw_text": text})
print(result["claim"])
print(result["decision"])