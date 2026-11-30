from sentence_transformers import CrossEncoder

reranker = CrossEncoder("cross-encoder/ms-marco-MiniLM-L-6-v2")


def rerank_documents(query: str, documents: list, top_k: int = 10):
    pairs = [[query, document.page_content] for document, hybrid_score in documents]

    scores = reranker.predict(pairs)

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

    # print("\n--- RERANKING RESULTS ---")

    # for (document, hybrid_score), rerank_score in reranked_documents[:15]:
    #     print(
    #         f"Chunk: {document.metadata.get('chunk_id')} | "
    #         f"Page: {document.metadata.get('page_number')} | "
    #         f"Hybrid: {float(hybrid_score):.4f} | "
    #         f"Rerank: {float(rerank_score):.4f}"
    #     )

    return results
