import os
from functools import lru_cache

from dotenv import load_dotenv
from langchain_qdrant import (
    QdrantVectorStore,
    FastEmbedSparse,
    RetrievalMode,
)

from app.services.embedding_service import get_embeddings
from app.services.qdrant_service import create_payload_indexes

load_dotenv()

QDRANT_URL = os.getenv("QDRANT_URL")
QDRANT_API_KEY = os.getenv("QDRANT_API_KEY")
COLLECTION_NAME = os.getenv("QDRANT_COLLECTION")


@lru_cache(maxsize=1)
def get_sparse_embeddings():
    return FastEmbedSparse(model_name="Qdrant/bm25")


def store_chunks(chunks):
    vector_store = QdrantVectorStore.from_documents(
        documents=chunks,
        embedding=get_embeddings(),
        sparse_embedding=get_sparse_embeddings(),
        url=QDRANT_URL,
        api_key=QDRANT_API_KEY,
        collection_name=COLLECTION_NAME,
        retrieval_mode=RetrievalMode.HYBRID,
    )

    create_payload_indexes()

    return vector_store
