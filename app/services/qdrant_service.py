import os
from qdrant_client import QdrantClient, models
from dotenv import load_dotenv

load_dotenv()


def create_payload_indexes():
    client = QdrantClient(
        url=os.getenv("QDRANT_URL"),
        api_key=os.getenv("QDRANT_API_KEY"),
    )

    collection = os.getenv("QDRANT_COLLECTION")

    indexes = {
        "metadata.user_id": models.PayloadSchemaType.KEYWORD,
        "metadata.document_id": models.PayloadSchemaType.KEYWORD,
        "metadata.chunk_id": models.PayloadSchemaType.INTEGER,
    }

    for field, schema in indexes.items():
        client.create_payload_index(
            collection_name=collection,
            field_name=field,
            field_schema=schema,
            wait=True,
        )
