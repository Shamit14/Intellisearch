import chromadb
from pathlib import Path
from typing import List
from app.config import settings
from app.services.models import get_model
from app.services.insights import generate_insight
from app.schemas import SearchRequest, SearchResponse, SearchResult


# ─── Init ChromaDB 

chroma_client = chromadb.PersistentClient(
    path=settings.CHROMA_PERSIST_DIR
)

collection = chroma_client.get_or_create_collection(
    name=settings.CHROMA_COLLECTION_NAME,
    metadata={"hnsw:space": "cosine"}
)


# ─── Embed Query 

def embed_query(query: str) -> List[float]:
    model = get_model()
    embedding = model.encode(
        query,
        convert_to_numpy=True
    )
    return embedding.tolist()


# ─── Parse Results 

def parse_results(
    chroma_results: dict,
    min_score: float
) -> List[SearchResult]:
    results = []

    documents = chroma_results.get("documents", [[]])[0]
    metadatas = chroma_results.get("metadatas", [[]])[0]
    distances = chroma_results.get("distances", [[]])[0]

    for document, metadata, distance in zip(documents, metadatas, distances):
        score = round(1 - (distance / 2), 4)

        if score < min_score:
            continue

        results.append(
            SearchResult(
                title=metadata.get("title", "Untitled"),
                snippet=document[:300],
                url=metadata.get("url", ""),
                score=score,
                source=metadata.get("source", ""),
            )
        )

    results.sort(key=lambda x: x.score, reverse=True)
    return results


# ─── Semantic Search 

async def semantic_search(request: SearchRequest) -> SearchResponse:
    query_embedding = embed_query(request.query)

    query_params = {
        "query_embeddings": [query_embedding],
        "n_results":        request.top_k,
        "include":          ["documents", "metadatas", "distances"]
    }

    if request.source_filter:
        query_params["where"] = {"source": {"$eq": request.source_filter}}

    try:
        chroma_results = collection.query(**query_params)
    except Exception as e:
        raise RuntimeError(f"ChromaDB query failed: {e}")

    results = parse_results(chroma_results, request.min_score)

    insight = None
    if results:
        top_snippets = [r.snippet for r in results[:5]]
        try:
            insight = await generate_insight(
                query=request.query,
                snippets=top_snippets
            )
        except Exception as e:
            print(f"⚠️ Insight generation failed: {type(e).__name__}: {e}")
            insight = None

    return SearchResponse(
        query=request.query,
        results=results,
        total=len(results),
        insight=insight
    )


# ─── Collection Stats 

def get_collection_stats() -> dict:
    return {
        "collection_name": settings.CHROMA_COLLECTION_NAME,
        "total_documents": collection.count(),
        "persist_dir":     str(Path(settings.CHROMA_PERSIST_DIR).resolve())
    }