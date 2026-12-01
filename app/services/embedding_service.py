from functools import lru_cache
from langchain_community.embeddings import FastEmbedEmbeddings


@lru_cache(maxsize=1)
def get_embeddings():
    return FastEmbedEmbeddings(
        model_name="sentence-transformers/all-MiniLM-L6-v2",
        batch_size=16,
        threads=2,
    )
