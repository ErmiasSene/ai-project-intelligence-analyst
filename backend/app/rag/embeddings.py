"""Local embeddings via sentence-transformers (no external API needed)."""
from typing import List
from functools import lru_cache
from app.config import settings


@lru_cache(maxsize=1)
def _get_model():
    from sentence_transformers import SentenceTransformer
    return SentenceTransformer(settings.embedding_model)


def embed_texts(texts: List[str]) -> List[List[float]]:
    model = _get_model()
    embeddings = model.encode(texts, normalize_embeddings=True, show_progress_bar=False)
    return [e.tolist() for e in embeddings]


def embed_query(text: str) -> List[float]:
    return embed_texts([text])[0]