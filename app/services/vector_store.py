import os

from dotenv import load_dotenv

from langchain_qdrant import QdrantVectorStore, FastEmbedSparse, RetrievalMode

from app.services.embedding_service import embeddings

from app.services.qdrant_service import create_payload_indexes

load_dotenv()

QDRANT_URL = os.getenv("QDRANT_URL")
QDRANT_API_KEY = os.getenv("QDRANT_API_KEY")
COLLECTION_NAME = os.getenv("QDRANT_COLLECTION")

sparse_embeddings = FastEmbedSparse(model_name="Qdrant/bm25")


def store_chunks(chunks):

    vector_store = QdrantVectorStore.from_documents(
        documents=chunks,
        embedding=embeddings,
        sparse_embedding=sparse_embeddings,
        url=QDRANT_URL,
        api_key=QDRANT_API_KEY,
        collection_name=COLLECTION_NAME,
        retrieval_mode=RetrievalMode.HYBRID,
    )

    create_payload_indexes()

    # print("\n--- CHUNK METADATA ---")
    # print(chunks[0].metadata)

    return vector_store
