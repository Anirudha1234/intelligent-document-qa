import os
from dotenv import load_dotenv
from qdrant_client import QdrantClient

load_dotenv()

client = QdrantClient(url=os.getenv("QDRANT_URL"))

records, _ = client.scroll(
    collection_name=os.getenv("QDRANT_COLLECTION"),
    limit=1,
    with_payload=True,
    with_vectors=False,
)

for record in records:
    print(record.payload)
