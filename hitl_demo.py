import json
import sqlite3
from langgraph.checkpoint.sqlite import SqliteSaver
from langgraph.types import Command
from app.graph.claim_graph import build_graph

rows = {}
for line in open("data/golden_claims.jsonl", encoding="utf-8"):
    r = json.loads(line)
    rows[r["id"]] = r

conn = sqlite3.connect("claims_state.db", check_same_thread=False)
graph = build_graph(review=True, checkpointer=SqliteSaver(conn))
cfg = {"configurable": {"thread_id": "G-012"}}

out = graph.invoke({"raw_text": rows["G-012"]["raw_text"]}, cfg)
print("PAUSED FOR HUMAN:", out.get("__interrupt__"))
print("waiting at node:", graph.get_state(cfg).next)

final = graph.invoke(Command(resume={"action": "approve", "note": "Invoices verified"}), cfg)
print("FINAL:", final["decision"].decision.value, "| human reviewed:", final.get("reviewed_by_human"))