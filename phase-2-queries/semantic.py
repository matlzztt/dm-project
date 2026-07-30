"""
Phase 2 - semantic retrieval pass.

The lexical index answers a lookup *by name* well and a paraphrase badly:
'how do I calm down a vampire who is frenzying' shares no vocabulary with
*Quell the Beast* and never retrieves it at all. `evaluate.py` measures that
separately precisely so the gap could be closed on evidence rather than faith.
This module supplies the missing score; `v5index.Index.search` combines it.

Design notes, in the order they cost time to work out:

**Embed name and breadcrumb with the body, not the body alone.** A power's
identity is its name; its body text is mechanics prose that reads much like
every other power's. 'Quell the Beast' is the part of that record a paraphrase
about calming a vampire can actually reach.

**Window rather than truncate.** bge takes 512 tokens, roughly 2,000
characters, and a sixth of the corpus is longer than that -- prose chunks
are heading-bounded, so a chunk runs as long as its section does. Silently
truncating would drop the tail of exactly the long rules sections most worth
retrieving. Each document is split into overlapping windows, every window is
embedded, and a document scores as its *best* window. The overlap exists so a
sentence split across a boundary still appears whole in one of the two.

**Store the corpus fingerprint.** Vectors and the lexical index are built from
the same `load_docs` output, and a stale vector file would silently score the
wrong documents -- the ids would still resolve, so nothing would look broken.
The fingerprint makes that failure loud instead.

Build:  python3 semantic.py           (~16 min on CPU, cached afterwards)
        V5_EMBED_MODEL=... python3 semantic.py   to build an alternate encoder
"""

from __future__ import annotations

import hashlib
import json
import os
import re

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))

# Overridable so a different encoder can be built and measured without editing
# code, and so both files survive side by side for an honest A/B. The vector
# file is named after the model: two encoders' vectors are not interchangeable,
# and silently loading the wrong ones would look like a retrieval regression
# rather than a mistake.
MODEL_NAME = os.environ.get("V5_EMBED_MODEL", "BAAI/bge-small-en-v1.5")


def vector_path(model: str = "") -> str:
    slug = re.sub(r"[^a-z0-9]+", "-", (model or MODEL_NAME).lower()).strip("-")
    return os.path.join(HERE, f"vectors.{slug}.npz")


# The historical filename, kept so an existing build keeps working.
LEGACY_PATH = os.path.join(HERE, "vectors.npz")
VECTOR_PATH = vector_path()

# bge is an asymmetric retrieval model: passages are embedded bare, queries are
# embedded behind this instruction. Omitting it is not a crash, just quietly
# worse retrieval, which is the kind of bug this project is built to avoid.
QUERY_PREFIX = "Represent this sentence for searching relevant passages: "

WINDOW_CHARS = 1800   # ~460 tokens, inside the 512 limit with headroom
OVERLAP_CHARS = 250   # so a sentence spanning a boundary survives in one window


def _windows(text: str) -> list[str]:
    """Split on whitespace boundaries into overlapping windows."""
    text = (text or "").strip()
    if len(text) <= WINDOW_CHARS:
        return [text] if text else [""]
    out, start = [], 0
    while start < len(text):
        end = start + WINDOW_CHARS
        if end < len(text):
            # Back off to the last space so a window never ends mid-word.
            space = text.rfind(" ", start + WINDOW_CHARS // 2, end)
            if space > start:
                end = space
        out.append(text[start:end].strip())
        if end >= len(text):
            break
        start = max(start + 1, end - OVERLAP_CHARS)
    return out


def doc_text(d: dict) -> str:
    """What actually gets embedded for a document."""
    head = " ".join(x for x in (d.get("name"), d.get("breadcrumb")) if x)
    return f"{head}\n{d.get('text') or ''}".strip()


def fingerprint(docs: list[dict]) -> str:
    """Identity of the corpus these vectors were built from."""
    h = hashlib.sha256()
    for d in docs:
        h.update(d["id"].encode("utf-8"))
        h.update(str(len(d.get("text") or "")).encode("utf-8"))
    return h.hexdigest()[:16]


_model = None


def _load_model():
    global _model
    if _model is None:
        import warnings
        warnings.filterwarnings("ignore")
        from sentence_transformers import SentenceTransformer
        _model = SentenceTransformer(MODEL_NAME)
    return _model


# ------------------------------------------------------------------ building

def build(docs: list[dict], path: str = VECTOR_PATH, batch_size: int = 64,
          verbose: bool = True) -> "Semantic":
    texts: list[str] = []
    owner: list[int] = []          # window -> document index
    for i, d in enumerate(docs):
        for w in _windows(doc_text(d)):
            texts.append(w)
            owner.append(i)

    if verbose:
        extra = len(texts) - len(docs)
        print(f"encoding {len(texts)} windows over {len(docs)} documents "
              f"({extra} from documents past the token limit)...")

    model = _load_model()
    vecs = model.encode(texts, batch_size=batch_size, convert_to_numpy=True,
                        normalize_embeddings=True, show_progress_bar=verbose)
    vecs = vecs.astype(np.float32)

    np.savez_compressed(path, vectors=vecs, owner=np.asarray(owner, dtype=np.int32),
                        meta=np.asarray([json.dumps({
                            "model": MODEL_NAME, "n_docs": len(docs),
                            "fingerprint": fingerprint(docs)})]))
    return Semantic(vecs, np.asarray(owner, dtype=np.int32), len(docs))


# ------------------------------------------------------------------ querying

class Semantic:
    def __init__(self, vectors: np.ndarray, owner: np.ndarray, n_docs: int):
        self.vectors = vectors
        self.owner = owner
        self.n_docs = n_docs

    @classmethod
    def load(cls, path: str = VECTOR_PATH, docs: list[dict] | None = None) -> "Semantic":
        z = np.load(path, allow_pickle=False)
        meta = json.loads(str(z["meta"][0]))
        if docs is not None and meta["fingerprint"] != fingerprint(docs):
            raise RuntimeError(
                "vectors.npz was built from a different corpus than the index "
                "currently loads. Re-run: python3 semantic.py")
        return cls(z["vectors"], z["owner"], meta["n_docs"])

    def scores(self, query: str) -> np.ndarray:
        """Cosine per document, taking each document's best window.

        Vectors are pre-normalised, so the dot product *is* the cosine.
        """
        q = _load_model().encode([QUERY_PREFIX + query], convert_to_numpy=True,
                                 normalize_embeddings=True).astype(np.float32)[0]
        sims = self.vectors @ q
        out = np.zeros(self.n_docs, dtype=np.float32)
        np.maximum.at(out, self.owner, sims)
        return out


def load(path: str = "", docs: list[dict] | None = None) -> Semantic | None:
    """Load vectors if they exist; None otherwise.

    Returning None rather than raising keeps the lexical index usable on a
    machine that has not built vectors -- the tool still answers, just without
    the semantic pass.

    Prefers the file named for the active model, falling back to the historical
    `vectors.npz` so an existing build is not orphaned by the rename.
    """
    for candidate in ([path] if path else [VECTOR_PATH, LEGACY_PATH]):
        if candidate and os.path.exists(candidate):
            return Semantic.load(candidate, docs)
    return None


if __name__ == "__main__":
    import time
    import v5index

    docs = v5index.load_docs(v5index.CORPUS)
    t = time.time()
    print(f"model: {MODEL_NAME}")
    sem = build(docs, path=VECTOR_PATH)
    size = os.path.getsize(VECTOR_PATH) / 1e6
    print(f"{sem.vectors.shape[0]} vectors x {sem.vectors.shape[1]} dims "
          f"-> {VECTOR_PATH} ({size:.1f} MB) in {time.time() - t:.0f}s")
