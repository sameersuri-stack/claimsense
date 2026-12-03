import re
from pathlib import Path
import numpy as np
from fastembed import TextEmbedding
from rank_bm25 import BM25Okapi

POLICY_DIR = Path("data/policies")
_embedder = None


def _get_embedder():
    global _embedder
    if _embedder is None:
        _embedder = TextEmbedding("BAAI/bge-small-en-v1.5")
    return _embedder


def _tokenize(text):
    return re.findall(r"[a-z0-9]+", text.lower())


class PolicyIndex:
    def __init__(self, policy_dir=POLICY_DIR):
        self.chunks = []
        for f in sorted(Path(policy_dir).glob("*_policy.md")):
            ctype = f.name.split("_")[0]
            body = f.read_text(encoding="utf-8")
            for m in re.finditer(r"\*\*([A-Z]+-\d+\.\d+)\*\*\s+(.+)", body):
                self.chunks.append(
                    {"clause_id": m.group(1), "text": m.group(2).strip(), "claim_type": ctype}
                )
        texts = [c["text"] for c in self.chunks]
        self.bm25 = BM25Okapi([_tokenize(t) for t in texts])
        vecs = np.array(list(_get_embedder().embed(texts)))
        self.vecs = vecs / np.linalg.norm(vecs, axis=1, keepdims=True)

    def search(self, query, claim_type=None, k=3):
        idx = [i for i, c in enumerate(self.chunks)
               if claim_type is None or c["claim_type"] == claim_type]
        bm = self.bm25.get_scores(_tokenize(query))
        q = np.array(list(_get_embedder().embed([query])))[0]
        q = q / np.linalg.norm(q)
        dense = self.vecs @ q
        bm_rank = {i: r for r, i in enumerate(sorted(idx, key=lambda i: -bm[i]))}
        de_rank = {i: r for r, i in enumerate(sorted(idx, key=lambda i: -dense[i]))}
        fused = {i: 1 / (60 + bm_rank[i]) + 1 / (60 + de_rank[i]) for i in idx}
        top = sorted(idx, key=lambda i: -fused[i])[:k]
        return [{**self.chunks[i], "score": round(fused[i], 4)} for i in top]