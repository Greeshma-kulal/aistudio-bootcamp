import json
from pathlib import Path
from retrieval import HybridRetriever


def normalize(text):
    return " ".join(text.lower().split())


tests = json.loads(
    Path("test_queries.json").read_text(encoding="utf-8")
)

faqs = json.loads(
    Path("../day-08-pdf-ingestion/faqs.json").read_text(
        encoding="utf-8"
    )
)

answers = {
    faq["id"]: faq["answer"]
    for faq in faqs
}

engine = HybridRetriever()

methods = [
    "Dense baseline",
    "Hybrid RRF",
    "Hybrid + Reranker"
]

hits = {
    method: {3: 0, 5: 0}
    for method in methods
}

details = []


def is_hit(results, expected_id, k):

    for doc_id in results[:k]:

        doc = engine.documents[doc_id]

        if (
            expected_id in doc["faq_ids"]
            and normalize(answers[expected_id])
            in normalize(doc["text"])
        ):
            return True

    return False


try:

    for index, test in enumerate(tests, start=1):

        query = test["query"]
        expected_id = test["expected_id"]

        dense = engine.dense_search(query)

        bm25 = engine.bm25_search(query)

        hybrid = engine.rrf(dense, bm25)

        reranked = engine.rerank(query, hybrid)

        results = {
            "Dense baseline": dense,
            "Hybrid RRF": hybrid,
            "Hybrid + Reranker": reranked
        }

        print(f"\nTest {index}: {query}")

        row = [str(index), query]

        for method, ranking in results.items():

            for k in [3, 5]:

                if is_hit(ranking, expected_id, k):
                    hits[method][k] += 1

            status = (
                "HIT" if is_hit(ranking, expected_id, 5)
                else "MISS"
            )

            row.append(status)

            print(f"{method}: {status}")

        details.append(row)

finally:
    engine.close()


report = [
    "# Day 9 - Retrieval Benchmark",
    "",
    "Day 8 heading-based hit-rate@3: 90% (English queries).",
    "",
    "Day 9 comparison uses the same 10 mixed-language queries for all methods.",
    "",
    "| Method | Hit-rate@3 | Hit-rate@5 |",
    "|---|---:|---:|"
]

print("\n========== BENCHMARK ==========")

for method in methods:

    rate3 = hits[method][3] / len(tests) * 100

    rate5 = hits[method][5] / len(tests) * 100

    print(f"{method}:")
    print(f"Hit-rate@3: {rate3:.2f}%")
    print(f"Hit-rate@5: {rate5:.2f}%")

    report.append(
        f"| {method} | {rate3:.2f}% | {rate5:.2f}% |"
    )

report.extend([
    "",
    "## Individual Results (Top 5)",
    "",
    "| Test | Query | Dense | Hybrid | Reranked |",
    "|---|---|---|---|---|"
])

for row in details:
    report.append("| " + " | ".join(row) + " |")

Path("benchmark.md").write_text(
    "\n".join(report),
    encoding="utf-8"
)

print("\nBenchmark saved to benchmark.md")