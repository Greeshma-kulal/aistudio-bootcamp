from sentence_transformers import SentenceTransformer
from qdrant_client import QdrantClient


class FAQSearch:

    def __init__(self):
        self.model = SentenceTransformer(
            "sentence-transformers/all-MiniLM-L6-v2",
            device="cpu"
        )

        self.client = QdrantClient(path="qdrant_db")

    def search(self, query, k=3):
        embedding = self.model.encode(
            query,
            normalize_embeddings=True
        )

        results = self.client.query_points(
            collection_name="faqs",
            query=embedding.tolist(),
            limit=k,
            with_payload=True
        ).points

        return results

    def close(self):
        self.client.close()


if __name__ == "__main__":
    engine = FAQSearch()

    try:
        while True:
            query = input("\nEnter your question (or exit): ")

            if query.lower().strip() == "exit":
                break

            if not query.strip():
                continue

            results = engine.search(query)

            print("\nTop 3 matching FAQs:")

            for rank, result in enumerate(results, start=1):
                print(f"\nRank: {rank}")
                print(f"FAQ ID: {result.id}")
                print(f"Question: {result.payload['question']}")
                print(f"Answer: {result.payload['answer']}")
                print(f"Similarity: {result.score:.4f}")

    finally:
        engine.close()