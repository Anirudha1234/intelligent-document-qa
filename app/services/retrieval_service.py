import os

from dotenv import load_dotenv

from langchain_qdrant import QdrantVectorStore, RetrievalMode

from app.services.embedding_service import get_embeddings
from app.services.vector_store import get_sparse_embeddings
from app.services.reranking_service import rerank_documents
from app.services.context_service import expand_context

from qdrant_client.http import models

load_dotenv()

QDRANT_URL = os.getenv("QDRANT_URL")
QDRANT_API_KEY = os.getenv("QDRANT_API_KEY")
COLLECTION_NAME = os.getenv("QDRANT_COLLECTION")

# sparse_embeddings = FastEmbedSparse(model_name="Qdrant/bm25")


def get_vector_store():

    return QdrantVectorStore.from_existing_collection(
        embedding=get_embeddings(),
        sparse_embedding=get_sparse_embeddings(),
        collection_name=COLLECTION_NAME,
        url=QDRANT_URL,
        api_key=QDRANT_API_KEY,
        retrieval_mode=RetrievalMode.HYBRID,
    )


def search_documents(query: str, user_id: str, k: int = 10):

    vector_store = get_vector_store()

    # Filter documents belonging to the authenticated user
    user_filter = models.Filter(
        must=[
            models.FieldCondition(
                key="metadata.user_id",
                match=models.MatchValue(value=user_id),
            )
        ]
    )

    # Step 1: Retrieve candidate chunks using hybrid search
    candidates = vector_store.similarity_search_with_score(
        query=query, k=60, filter=user_filter
    )

    # for document, score in candidates:
    #     print(
    #         "Chunk:",
    #         document.metadata.get("chunk_id"),
    #         "| Page:",
    #         document.metadata.get("page_number"),
    #         "| Score:",
    #         round(float(score), 4),
    #     )

    # Step 2: Rerank candidates using reranking model
    results = rerank_documents(query=query, documents=candidates, top_k=k)

    return expand_context(results)
