# services/chroma.py
import chromadb
from pathlib import Path
from app.config import settings

Path(settings.CHROMA_PERSIST_DIR).mkdir(parents=True, exist_ok=True)

chroma_client = chromadb.PersistentClient(path=settings.CHROMA_PERSIST_DIR)

collection = chroma_client.get_or_create_collection(
    name=settings.CHROMA_COLLECTION_NAME, metadata={"hnsw:space": "cosine"}
)
