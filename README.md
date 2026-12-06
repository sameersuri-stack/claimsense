# ClaimSense

A multi-agent insurance claims copilot built with **LangGraph**. It extracts claim details, retrieves the matching policy clauses with hybrid search, decides approve / reject / escalate with cited clauses, and pauses for a human adjuster on risky claims.

## Architecture

```mermaid
flowchart LR
    A["Claim text"]
    B["Guard: PII redaction + injection check"]
    C["Extract: fast LLM"]
    D["Retrieve: BM25 + embeddings + RRF"]
    E["Decide: strong LLM + citations"]
    F{"Escalated?"}
    G["Human review: LangGraph interrupt"]
    H["Decision"]
    A --> B
    B --> C
    C --> D
    D --> E
    E --> F
    F -- yes --> G
    F -- no --> H
    G --> H
```

- **Guard:** redacts emails, phones, PAN and Aadhaar before any LLM call, and forces escalation if the claim contains instruction-like text.
- **Retrieval:** policies are split into clauses, then searched with BM25 and local embeddings (fastembed) fused with reciprocal rank fusion.
- **Models:** NVIDIA NIM with two tiers: a fast model for extraction and a larger model for decisions.
- **Human-in-the-loop:** escalated claims pause with a SQLite checkpoint and resume through the API.
- **Serving:** FastAPI backend and a Streamlit UI for submission and adjuster review.

## Evaluation

| Run | Claims | Decision accuracy | Citation hit | Errors |
|---|---|---|---|---|
| Baseline (first version) | 48 | 93.8% | 64.6% | 3 |
| v2 (JSON parsing + citation validation) | 48 | 100% | 100% | 0 |
| v3 (with guardrails) | 48 | 100% | 100% | 0 |
| Hard set (adversarial) | 13 | 100% | 100% | 0 |

Average latency is about 30 s per claim. The golden set is synthetic with one rule per claim, and the hard set is small, so these numbers show the pipeline works but not that it generalises to real claims.

### What the failures taught

- Structured output through the provider API failed on some inputs (HTTP 400), so I switched to prompting for JSON and validating it with Pydantic.
- The fast model ran out of tokens on hidden reasoning and returned truncated JSON, so I raised the token limit.
- Citations were missing on approvals until I validated them against the retrieved clause IDs and retried when none were valid.

## Run it

```bat
python -m venv .venv
.venv\Scripts\activate.bat
pip install -r requirements.txt
```

Create a `.env` file:

```text
NVIDIA_API_KEY=your-key
NIM_MODEL=nvidia/nemotron-3.5-lightning-30b-a3b
NIM_MODEL_STRONG=nvidia/nemotron-3-ultra-550b-a55b
```

```bat
python generate_data.py
python run_evals.py
uvicorn app.api.main:app
streamlit run ui_app.py
```

## Limitations

- Synthetic policies and claims, not real insurance data.
- The injection check is a regex layer plus prompt hardening, not a complete defense.
- Large models make each claim slow (about 30 s).

## Roadmap

- CI for guardrail tests, Docker image, audit log and tracing.
- TensorRT-optimised model served as an agent tool through MCP.

## Docker

Build and run the API in a container: docker build -t claimsense . then docker run --rm -p 8000:8000 --env-file .env claimsense
