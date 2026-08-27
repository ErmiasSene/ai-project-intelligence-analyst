"""High-level retrieval used by the agent tool."""
from typing import List, Dict, Any
from app.rag.vector_store import search


def retrieve(query: str, top_k: int = 4) -> List[Dict[str, Any]]:
    return search(query=query, top_k=top_k)