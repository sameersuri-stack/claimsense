import json
from app.llm import get_llm

rows = {}
for line in open("data/golden_claims.jsonl", encoding="utf-8"):
    r = json.loads(line)
    rows[r["id"]] = r

prompt = (
    "Extract the insurance claim as JSON with keys claim_id, policy_number, "
    "claimant_name, claim_type, incident_date, report_date, amount_claimed, "
    "description. Reply with ONLY the JSON.\n\n" + rows["G-032"]["raw_text"]
)

for strong in (False, True):
    r = get_llm(strong=strong).invoke(prompt)
    print("\n=== strong =", strong)
    print("content:", repr(r.content)[:400])
    print("finish:", r.response_metadata.get("finish_reason"))
    print("extra keys:", list(r.additional_kwargs.keys()))