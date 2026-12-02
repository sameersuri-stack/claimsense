from typing import TypedDict
from langgraph.graph import StateGraph, START, END
from app.llm import get_llm
from app.schemas.claim import Claim, ClaimDecision


class ClaimState(TypedDict, total=False):
    raw_text: str
    claim: Claim
    decision: ClaimDecision


def extract_node(state: ClaimState):
    llm = get_llm().with_structured_output(Claim)
    claim = llm.invoke(
        "Extract the insurance claim details from this text. "
        "Dates must be YYYY-MM-DD.\n\n" + state["raw_text"]
    )
    return {"claim": claim}


def decide_node(state: ClaimState):
    claim = state["claim"]
    llm = get_llm(strong=True).with_structured_output(ClaimDecision)
    decision = llm.invoke(
        "You are an insurance claims adjuster. Decide approve, reject or "
        "escalate for this claim. Escalate if unsure or the amount is large.\n\n"
        + claim.model_dump_json()
    )
    decision.claim_id = claim.claim_id
    return {"decision": decision}


def build_graph():
    g = StateGraph(ClaimState)
    g.add_node("extract", extract_node)
    g.add_node("decide", decide_node)
    g.add_edge(START, "extract")
    g.add_edge("extract", "decide")
    g.add_edge("decide", END)
    return g.compile()