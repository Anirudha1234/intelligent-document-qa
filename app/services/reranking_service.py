from functools import lru_cache
from sentence_transformers import CrossEncoder


@lru_cache(maxsize=1)
def get_reranker():
    return CrossEncoder(
        "cross-encoder/ms-marco-MiniLM-L-6-v2",
        device="cpu",
    )


def rerank_documents(query: str, documents: list, top_k: int = 10):

    reranker = get_reranker()

    pairs = [[query, document.page_content] for document, hybrid_score in documents]

    scores = reranker.predict(pairs, batch_size=8)

    reranked_documents = sorted(
        zip(documents, scores),
        key=lambda x: x[1],
        reverse=True,
    )

    results = []

    for (document, hybrid_score), rerank_score in reranked_documents[:top_k]:
        results.append(
            {
                "text": document.page_content,
                "metadata": document.metadata,
                "hybrid_score": float(hybrid_score),
                "rerank_score": float(rerank_score),
            }
        )

    return results
