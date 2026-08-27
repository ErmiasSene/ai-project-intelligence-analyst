"""Simple JSON-file-backed vector store for portability.
For production, swap this for MySQL FULLTEXT + a vector plugin,
or an external service like Pinecone / Weaviate.
"""
import json
import os
from typing import List, Dict, Any
import numpy as np

from app.rag.embeddings import embed_texts

STORE_PATH = os.path.join(os.path.dirname(__file__), "..", "..", "data", "vector_store.json")


def _ensure_dir():
    os.makedirs(os.path.dirname(STORE_PATH), exist_ok=True)


def _load() -> List[Dict[str, Any]]:
    _ensure_dir()
    if not os.path.exists(STORE_PATH):
        return []
    with open(STORE_PATH, "r", encoding="utf-8") as f:
        return json.load(f)


def _save(records: List[Dict[str, Any]]):
    _ensure_dir()
    with open(STORE_PATH, "w", encoding="utf-8") as f:
        json.dump(records, f)


def add_documents(document_name: str, chunks: List[str], metadata: Dict[str, Any] = None):
    if not chunks:
        return
    embeddings = embed_texts(chunks)
    records = _load()
    base_idx = len(records)
    for i, (chunk, emb) in enumerate(zip(chunks, embeddings)):
        records.append({
            "id": base_idx + i, "document_name": document_name,
            "chunk_index": i, "content": chunk,
            "embedding": emb, "metadata": metadata or {},
        })
    _save(records)


def search(query: str, top_k: int = 4) -> List[Dict[str, Any]]:
    records = _load()
    if not records:
        return []
    q_emb = np.array(embed_texts([query])[0], dtype=np.float32)
    scored = []
    for r in records:
        e = np.array(r["embedding"], dtype=np.float32)
        score = float(np.dot(q_emb, e))  # cosine since normalized
        scored.append((score, r))
    scored.sort(key=lambda x: x[0], reverse=True)
    return [
        {"id": r["id"], "document_name": r["document_name"],
         "chunk_index": r["chunk_index"], "content": r["content"],
         "score": round(score, 4)}
        for score, r in scored[:top_k]
    ]