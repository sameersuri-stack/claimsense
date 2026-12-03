\# ClaimSense



A multi-agent insurance claims copilot built with \*\*LangGraph\*\*. It extracts claim details, retrieves the matching policy clauses with hybrid search, decides approve / reject / escalate with cited clauses, and pauses for a human adjuster on risky claims.



\## Architecture



```mermaid

flowchart LR

&#x20;   A\[Claim text] --> B\[Guard: PII redaction + injection check]

&#x20;   B --> C\[Extract: fast LLM]

&#x20;   C --> D\[Retrieve: BM25 + embeddings + RRF]

&#x20;   D --> E\[Decide: strong LLM + citations]

&#x20;   E --> F{Escalated?}

&#x20;   F -- yes --> G\[Human review: LangGraph interrupt]

&#x20;   F -- no --> H\[Decision]

&#x20;   G --> H

```



\- \*\*Guard:\*\* redacts emails, phones, PAN and Aadhaar before any LLM call, and forces escalation if the claim contains instruction-like text.

\- \*\*Retrieval:\*\* policies are split into clauses, then searched with BM25 and local embeddings (fastembed) fused with reciprocal rank fusion.

\- \*\*Models:\*\* NVIDIA NIM with two tiers: a fast model for extraction and a larger model for decisions.

\- \*\*Human-in-the-loop:\*\* escalated claims pause with a SQLite checkpoint and resume through the API.

\- \*\*Serving:\*\* FastAPI backend and a Streamlit UI for submission and adjuster review.



\## Evaluation



| Run | Claims | Decision accuracy | Citation hit | Errors |

|---|---|---|---|---|

| Baseline (first version) | 48 | 93.8% | 64.6% | 3 |

| v2 (JSON parsing + citation validation) | 48 | 100% | 100% | 0 |

| v3 (with guardrails) | 48 | 100% | 100% | 0 |

| Hard set (adversarial) | 13 | 100% | 100% | 0 |



Average latency is about 30 s per claim. The golden set is synthetic with one rule per claim, and the hard set is small, so these numbers show the pipeline works but not that it generalises to real claims.



\### What the failures taught

\- Structured output through the provider API failed on some inputs (HTTP 400), so I switched to prompting for JSON and validating it with Pydantic.

\- The fast model ran out of tokens on hidden reasoning and returned truncated JSON, so I raised the token limit.

\- Citations were missing on approvals until I validated them against the retrieved clause IDs and retried when none were valid.



\## Run it



```bash

python -m venv .venv

.venv\\Scripts\\activate.bat

pip install -r requirements.txt

```

Create a `.env` file:

```

NVIDIA\_API\_KEY=your-key

NIM\_MODEL=nvidia/nemotron-3.5-lightning-30b-a3b

NIM\_MODEL\_STRONG=nvidia/nemotron-3-ultra-550b-a55b

```

```bash

python generate\_data.py          # policies + golden claims

python run\_evals.py              # full eval

uvicorn app.api.main:app         # API

streamlit run ui\_app.py          # UI

```



\## Limitations

\- Synthetic policies and claims, not real insurance data.

\- The injection check is a regex layer plus prompt hardening, not a complete defense.

\- Large models make each claim slow (about 30 s).

