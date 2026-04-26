
import math
import os
from typing import List, Tuple
from dotenv import load_dotenv
load_dotenv()  # Load environment variables from .env file


_vector_store: List[dict] = []  # [{id, text, vector}]


def cosine_similarity(vec_a: List[float], vec_b: List[float]) -> float:
    """Computes cosine similarity between two vectors."""
    dot = sum(a * b for a, b in zip(vec_a, vec_b))
    norm_a = math.sqrt(sum(a ** 2 for a in vec_a))
    norm_b = math.sqrt(sum(b ** 2 for b in vec_b))
    if norm_a == 0 or norm_b == 0:
        return 0.0
    return dot / (norm_a * norm_b)


def simple_hash_embed(text: str, dim: int = 64) -> List[float]:
    """
    Deterministic pseudo-embedding using character hash values.
    USE ONLY FOR TESTING — replace with real embeddings in production.
    """
    import hashlib
    seed = int(hashlib.md5(text.lower().encode()).hexdigest(), 16)
    vec = []
    for i in range(dim):
        seed = (seed * 1664525 + 1013904223) & 0xFFFFFFFF
        val = ((seed & 0xFFFF) / 65535.0) * 2 - 1  
        vec.append(val)
    return vec

async def get_embedding(text: str) -> List[float]:
    mistral_key = os.getenv("MISTRAL_API_KEY")

    if mistral_key:
        try:
            import httpx
            async with httpx.AsyncClient(timeout=10.0) as client:
                resp = await client.post(
                    "https://api.mistral.ai/v1/embeddings",
                    headers={"Authorization": f"Bearer {mistral_key}"},
                    json={
                        "model": "mistral-embed",
                        "input": text
                    }
                )
                resp.raise_for_status()
                return resp.json()["data"][0]["embedding"]
        except Exception as e:
            print(f"Mistral embedding failed, using fallback: {e}")

    return simple_hash_embed(text)


async def store_vector(doc_id: str, text: str) -> None:
    """Embeds text and stores it in the vector store."""
    vector = await get_embedding(text)
    _vector_store.append({"id": doc_id, "text": text, "vector": vector})


async def search_similar(query: str, top_k: int = 3) -> List[Tuple[str, float, str]]:
    """
    Finds the most similar stored documents for a given query.

    Returns:
        List of (doc_id, similarity_score, text) tuples
    """
    if not _vector_store:
        return []

    query_vec = await get_embedding(query)
    scored = []

    for item in _vector_store:
        score = cosine_similarity(query_vec, item["vector"])
        scored.append((item["id"], score, item["text"]))

    scored.sort(key=lambda x: x[1], reverse=True)
    return scored[:top_k]


async def seed_sample_leads():
    """Seeds the vector store with sample historical leads for demo purposes."""
    samples = [
        ("lead_001", "Need urgent CRM integration, budget 10k, timeline 2 weeks"),
        ("lead_002", "Exploring options for marketing automation, no rush"),
        ("lead_003", "Just browsing, no budget confirmed yet"),
        ("lead_004", "CEO wants this deployed by end of quarter, high priority"),
    ]
    for doc_id, text in samples:
        await store_vector(doc_id, text)
