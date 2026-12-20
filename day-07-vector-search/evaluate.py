import json
from search import FAQSearch

with open("test_queries.json", encoding="utf-8") as f:
    test_queries = json.load(f)

engine = FAQSearch()
hits = 0

try:
    for i, test in enumerate(test_queries, start=1):

        results = engine.search(test["query"], k=3)

        retrieved_ids = [result.id for result in results]

        expected_id = test["expected_id"]

        is_hit = expected_id in retrieved_ids

        if is_hit:
            hits += 1

        print(f"\nTest {i}: {test['query']}")
        print(f"Expected ID: {expected_id}")
        print(f"Retrieved IDs: {retrieved_ids}")
        print(f"Result: {'HIT' if is_hit else 'MISS'}")

    hit_rate = hits / len(test_queries)

    print("\n========== EVALUATION ==========")
    print(f"Total queries: {len(test_queries)}")
    print(f"Successful hits: {hits}")
    print(f"Hit-rate@3: {hit_rate:.2%}")

finally:
    engine.close()