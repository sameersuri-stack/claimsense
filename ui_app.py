import requests
import streamlit as st

API = "http://127.0.0.1:8000"
st.set_page_config(page_title="ClaimSense", layout="wide")
st.title("ClaimSense: Claims Copilot")

if "pending" not in st.session_state:
    st.session_state.pending = {}

SAMPLE = (
    "Claim C-3001 under policy POL-AUTO-555. Priya Nair reports that on 2026-11-18 "
    "the insured car was hit by another vehicle at a junction. The claim was reported "
    "to the insurer on 2026-11-20. Estimated cost: INR 285,000. Claim type: auto."
)

submit_tab, review_tab = st.tabs(["Submit claim", "Adjuster review"])

with submit_tab:
    cid = st.text_input("Claim ID", "C-3001")
    text = st.text_area("Claim text", SAMPLE, height=180)
    if st.button("Submit claim", type="primary"):
        with st.spinner("Agents are working (30-60 seconds)..."):
            try:
                r = requests.post(f"{API}/claims", json={"claim_id": cid, "raw_text": text}, timeout=300)
                r.raise_for_status()
                data = r.json()
            except Exception as e:
                st.error(f"Request failed: {e}")
                st.stop()
        if data["status"] == "pending_review":
            st.session_state.pending[cid] = data["review_request"]
            st.warning("Escalated: waiting for a human adjuster. Open the Adjuster review tab.")
        else:
            d = data["decision"]
            st.success(f"Decision: {d['decision'].upper()} (confidence {d['confidence']})")
            st.write(d["reasoning"])
            st.write("Citations:", ", ".join(d["policy_citations"]))

with review_tab:
    if not st.session_state.pending:
        st.info("No claims waiting for review.")
    for pid, req in list(st.session_state.pending.items()):
        with st.container(border=True):
            st.subheader(f"Claim {pid}")
            st.write("AI reasoning:", req["ai_reasoning"])
            st.write("Citations:", ", ".join(req["citations"]))
            note = st.text_input("Adjuster note", key=f"note_{pid}")
            c1, c2 = st.columns(2)
            for col, action in ((c1, "approve"), (c2, "reject")):
                if col.button(action.capitalize(), key=f"{action}_{pid}"):
                    r = requests.post(f"{API}/claims/{pid}/review",
                                      json={"action": action, "note": note}, timeout=300)
                    if r.ok:
                        del st.session_state.pending[pid]
                        st.success(f"{pid}: {action}d")
                        st.rerun()
                    else:
                        st.error(r.text)