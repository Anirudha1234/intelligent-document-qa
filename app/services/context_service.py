from dotenv import load_dotenv
from qdrant_client import QdrantClient, models
import os

load_dotenv()

client = QdrantClient(url=os.getenv("QDRANT_URL"), api_key=os.getenv("QDRANT_API_KEY"))
COLLECTION_NAME = os.getenv("QDRANT_COLLECTION")


def expand_context(results: list):
    expanded = {}

    for result in results:
        metadata = result["metadata"]

        document_id = metadata["document_id"]
        chunk_id = metadata["chunk_id"]

        query_filter = models.Filter(
            must=[
                models.FieldCondition(
                    key="metadata.document_id",
                    match=models.MatchValue(value=document_id),
                ),
                models.FieldCondition(
                    key="metadata.chunk_id",
                    range=models.Range(gte=max(0, chunk_id - 1), lte=chunk_id + 1),
                ),
            ]
        )

        records, _ = client.scroll(
            collection_name=COLLECTION_NAME,
            scroll_filter=query_filter,
            limit=3,
            with_payload=True,
            with_vectors=False,
        )

        for record in records:
            payload = record.payload
            chunk_metadata = payload["metadata"]

            key = (chunk_metadata["document_id"], chunk_metadata["chunk_id"])

            if key not in expanded:
                expanded[key] = {
                    "text": payload["page_content"],
                    "metadata": chunk_metadata,
                    "hybrid_score": None,
                    "rerank_score": None,
                    "is_retrieved": False,
                }

        # Mark the original retrieved chunk and preserve its scores.
        key = (document_id, chunk_id)

        expanded[key].update(
            {
                "hybrid_score": result["hybrid_score"],
                "rerank_score": result["rerank_score"],
                "is_retrieved": True,
            }
        )

    return sorted(
        expanded.values(),
        key=lambda item: (
            item["metadata"]["document_id"],
            item["metadata"]["chunk_id"],
        ),
    )
