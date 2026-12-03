import sqlite3
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from langgraph.checkpoint.sqlite import SqliteSaver
from langgraph.types import Command
from app.graph.claim_graph import build_graph

app = FastAPI(title="ClaimSense")
conn = sqlite3.connect("claims_state.db", check_same_thread=False)
graph = build_graph(review=True, checkpointer=SqliteSaver(conn))


class ClaimIn(BaseModel):
    claim_id: str
    raw_text: str


class ReviewIn(BaseModel):
    action: str
    note: str = ""


def cfg(cid):
    return {"configurable": {"thread_id": cid}}


@app.post("/claims")
def submit_claim(body: ClaimIn):
    out = graph.invoke({"raw_text": body.raw_text}, cfg(body.claim_id))
    if out.get("__interrupt__"):
        return {"status": "pending_review", "review_request": out["__interrupt__"][0].value}
    return {"status": "decided", "decision": out["decision"].model_dump(mode="json")}


@app.post("/claims/{claim_id}/review")
def review_claim(claim_id: str, body: ReviewIn):
    if body.action not in ("approve", "reject"):
        raise HTTPException(400, "action must be approve or reject")
    if not graph.get_state(cfg(claim_id)).next:
        raise HTTPException(404, "no claim waiting for review")
    out = graph.invoke(Command(resume=body.model_dump()), cfg(claim_id))
    return {"status": "decided", "decision": out["decision"].model_dump(mode="json")}


@app.get("/claims/{claim_id}")
def get_claim(claim_id: str):
    st = graph.get_state(cfg(claim_id))
    if not st.values:
        raise HTTPException(404, "claim not found")
    d = st.values.get("decision")
    return {
        "status": "pending_review" if st.next else "decided",
        "decision": d.model_dump(mode="json") if d else None,
    }