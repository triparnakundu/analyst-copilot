"""
Lightweight RAG helper using sentence-transformers embeddings and cosine similarity.
Builds/loads a local store of report/document chunks and lets the LLM
answer questions grounded in those chunks.
"""
from __future__ import annotations

import pickle
from pathlib import Path
from typing import List, Tuple

import numpy as np
from functools import lru_cache

from sentence_transformers import SentenceTransformer

from .agent import complete

DATA_DIR = Path(__file__).resolve().parent.parent / "data"
REPORTS_DIR = DATA_DIR / "reports"
DOCS_DIR = Path(__file__).resolve().parent.parent / "docs"
STORE_PATH = DATA_DIR / "rag_store.pkl"
EMBED_MODEL = "all-MiniLM-L6-v2"


@lru_cache(maxsize=1)
def _load_model() -> SentenceTransformer:
    return SentenceTransformer(EMBED_MODEL)


def _chunk_text(text: str, chunk_size: int = 350) -> List[str]:
    words = text.split()
    chunks = []
    for i in range(0, len(words), chunk_size):
        chunk = " ".join(words[i : i + chunk_size])
        if chunk.strip():
            chunks.append(chunk)
    return chunks


def build_store() -> None:
    documents: List[Tuple[str, str]] = []
    for directory in [REPORTS_DIR, DOCS_DIR]:
        if not directory.exists():
            continue
        for path in directory.glob("**/*.md"):
            text = path.read_text(encoding="utf-8")
            for idx, chunk in enumerate(_chunk_text(text)):
                documents.append((f"{path.name}#chunk-{idx}", chunk))
    if not documents:
        raise RuntimeError("No markdown documents found for RAG.")
    model = _load_model()
    embeddings = model.encode([chunk for _, chunk in documents])
    store = {"embeddings": embeddings, "documents": documents, "model": EMBED_MODEL}
    STORE_PATH.parent.mkdir(parents=True, exist_ok=True)
    with open(STORE_PATH, "wb") as f:
        pickle.dump(store, f)


def _load_store():
    if not STORE_PATH.exists():
        build_store()
    with open(STORE_PATH, "rb") as f:
        store = pickle.load(f)
    if store.get("model") != EMBED_MODEL:
        # Rebuild to ensure embedding compatibility
        build_store()
        with open(STORE_PATH, "rb") as f:
            store = pickle.load(f)
    return store


def rag_answer(question: str, k: int = 4) -> dict:
    store = _load_store()
    documents = store["documents"]
    embeddings = store["embeddings"]
    model = _load_model()
    query_vec = model.encode([question])[0]
    sims = np.dot(embeddings, query_vec) / (
        np.linalg.norm(embeddings, axis=1) * np.linalg.norm(query_vec) + 1e-9
    )
    top_indices = sims.argsort()[-k:][::-1]
    retrieved = [documents[i] for i in top_indices]
    context = "\n\n".join(f"{doc_id}: {text}" for doc_id, text in retrieved)
    system = (
        "You are an analyst assistant. Answer the question using ONLY the provided context. "
        "Cite the document ids (e.g., arr_summary_q1.md#chunk-0). If the answer is not present, "
        "say so."
    )
    answer = complete(f"Context:\n{context}\n\nQuestion: {question}", system=system)
    return {"answer": answer, "sources": [doc_id for doc_id, _ in retrieved]}
