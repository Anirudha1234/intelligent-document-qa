import json
import os
import time
from pathlib import Path
from statistics import mean

from dotenv import load_dotenv

from app.services.retrieval_service import search_documents
from app.services.llm_service import generate_answer

load_dotenv()

USER_ID = os.getenv("EVALUATION_USER_ID")
DATASET_PATH = Path("evaluation/test_dataset.json")
RESULTS_DIR = Path("evaluation/results")

RESULTS_DIR.mkdir(parents=True, exist_ok=True)

if not USER_ID:
    raise ValueError("EVALUATION_USER_ID is missing from .env")

with DATASET_PATH.open("r", encoding="utf-8") as file:
    dataset = json.load(file)


def evaluate_retrieval(expected_pages, context):

    retrieved_pages = {
        item["metadata"].get("page_number")
        for item in context
        if item["metadata"].get("page_number") is not None
    }

    if not expected_pages:
        return {
            "recall": None,
            "precision": None,
            "retrieved_pages": sorted(retrieved_pages),
        }

    expected_pages = set(expected_pages)

    relevant_retrieved = expected_pages & retrieved_pages

    recall = len(relevant_retrieved) / len(expected_pages)

    precision = len(relevant_retrieved) / len(retrieved_pages) if retrieved_pages else 0

    return {
        "recall": recall,
        "precision": precision,
        "retrieved_pages": sorted(retrieved_pages),
    }


results = []

for index, item in enumerate(dataset, start=1):

    query = item["question"]

    print(f"\nEvaluating {index}/{len(dataset)}: {query}")

    # Retrieval latency
    retrieval_start = time.perf_counter()

    context = search_documents(query=query, user_id=USER_ID, k=5)
    print("Retrieved chunks:", len(context))

    for chunk in context:
        print(
            {
                "page_number": chunk.get("metadata", {}).get("page_number"),
                "score": chunk.get("score"),
                "text_preview": chunk.get("text", "")[:100],
            }
        )

    retrieval_latency = time.perf_counter() - retrieval_start

    retrieval_metrics = evaluate_retrieval(item["relevant_pages"], context)

    # Generation latency
    generation_start = time.perf_counter()

    if context:
        answer = generate_answer(query=query, context=context, history=[])
    else:
        answer = (
            "I could not find any relevant information " "in your uploaded documents."
        )

    generation_latency = time.perf_counter() - generation_start

    result = {
        "question": query,
        "expected_answer": item["expected_answer"],
        "generated_answer": answer,
        "retrieval_metrics": retrieval_metrics,
        "retrieval_latency_seconds": round(retrieval_latency, 3),
        "generation_latency_seconds": round(generation_latency, 3),
        "total_latency_seconds": round(retrieval_latency + generation_latency, 3),
    }

    results.append(result)

    print("Recall:", retrieval_metrics["recall"])
    print("Precision:", retrieval_metrics["precision"])
    print("Retrieval latency:", round(retrieval_latency, 3))
    print("Generation latency:", round(generation_latency, 3))


# Aggregate metrics
measurable_results = [
    item for item in results if item["retrieval_metrics"]["recall"] is not None
]

summary = {
    "total_questions": len(results),
    "average_recall": (
        mean([item["retrieval_metrics"]["recall"] for item in measurable_results])
        if measurable_results
        else None
    ),
    "average_context_precision": (
        mean([item["retrieval_metrics"]["precision"] for item in measurable_results])
        if measurable_results
        else None
    ),
    "average_retrieval_latency": mean(
        [item["retrieval_latency_seconds"] for item in results]
    ),
    "average_generation_latency": mean(
        [item["generation_latency_seconds"] for item in results]
    ),
    "average_total_latency": mean([item["total_latency_seconds"] for item in results]),
}

output = {"summary": summary, "results": results}

output_path = RESULTS_DIR / "evaluation_report.json"

with output_path.open("w", encoding="utf-8") as file:
    json.dump(output, file, indent=4, ensure_ascii=False)

print("\n========== EVALUATION SUMMARY ==========")
print(json.dumps(summary, indent=4))
print("\nReport saved to:", output_path)
