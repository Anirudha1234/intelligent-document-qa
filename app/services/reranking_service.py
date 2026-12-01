def rerank_documents(query: str, documents: list, top_k: int = 10):

    # Use Qdrant hybrid search scores instead of loading CrossEncoder
    ranked_documents = sorted(
        documents,
        key=lambda x: float(x[1]),
        reverse=True,
    )

    results = []

    for document, hybrid_score in ranked_documents[:top_k]:
        results.append(
            {
                "text": document.page_content,
                "metadata": document.metadata,
                "hybrid_score": float(hybrid_score),
                "rerank_score": None,
            }
        )

    return results
