import uuid
import chromadb
from pathlib import Path
from typing import List
from app.config import settings
from app.services.models import get_model



# ─── Init ChromaDB 

Path(settings.CHROMA_PERSIST_DIR).mkdir(parents=True, exist_ok=True)

chroma_client = chromadb.PersistentClient(
    path=settings.CHROMA_PERSIST_DIR
)

collection = chroma_client.get_or_create_collection(
    name=settings.CHROMA_COLLECTION_NAME,
    metadata={"hnsw:space": "cosine"}
)


# ─── Chunking 

def chunk_text(
    text: str,
    chunk_size: int = 400,
    overlap: int = 50
) -> List[str]:
    words = text.split()
    chunks = []
    start = 0

    while start < len(words):
        end = start + chunk_size
        chunk = " ".join(words[start:end])

        if len(chunk.strip()) > 50:
            chunks.append(chunk)

        start += chunk_size - overlap

    return chunks


# ─── Generate Embeddings 

def generate_embeddings(chunks: List[str]) -> List[List[float]]:
    model = get_model()
    embeddings = model.encode(
        chunks,
        batch_size=32,
        show_progress_bar=True,
        convert_to_numpy=True
    )
    return embeddings.tolist()


# ─── Store in ChromaDB 

def store_in_chromadb(
    chunks: List[str],
    embeddings: List[List[float]],
    metadata: dict,
    page_url: str
) -> None:
    ids = [
        f"{page_url}-chunk-{i}-{uuid.uuid4().hex[:8]}"
        for i in range(len(chunks))
    ]

    metadatas = [
        {
            "url":         metadata["url"],
            "title":       metadata["title"],
            "description": metadata["description"],
            "source":      metadata["source"],
            "chunk_index": i,
        }
        for i in range(len(chunks))
    ]

    try:
        collection.add(
            ids=ids,
            documents=chunks,
            embeddings=embeddings,
            metadatas=metadatas
        )
    except Exception as e:
        raise RuntimeError(f"Failed to store in ChromaDB: {e}")


# ─── Embed Pages 

def embed_pages(pages: List[dict]) -> None:
    print(f"\nEmbedding {len(pages)} pages...\n")

    total_chunks = 0

    for i, page in enumerate(pages):
        print(f"[{i + 1}/{len(pages)}] {page['title']}")

        chunks = chunk_text(page["content"])

        if not chunks:
            print(f"No chunks generated for {page['url']}")
            continue

        print(f"{len(chunks)} chunks generated")

        embeddings = generate_embeddings(chunks)

        try:
            store_in_chromadb(
                chunks=chunks,
                embeddings=embeddings,
                metadata=page,
                page_url=page["url"]
            )
            total_chunks += len(chunks)
            print(f"✅ Stored in ChromaDB")

        except RuntimeError as e:
            print(f"Failed — {e}")
            continue

    print(f"\nDone! {total_chunks} total chunks stored in ChromaDB")
    print(f"Collection  : {settings.CHROMA_COLLECTION_NAME}")
    print(f"Persisted at: {str(Path(settings.CHROMA_PERSIST_DIR).resolve())}")


# ─── Stats 

def get_collection_stats() -> dict:
    return {
        "collection_name": settings.CHROMA_COLLECTION_NAME,
        "total_chunks":    collection.count(),
        "persist_dir":     str(Path(settings.CHROMA_PERSIST_DIR).resolve())
    }