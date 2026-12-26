from pathlib import Path
from collections import defaultdict

import regex
from rank_bm25 import BM25Okapi
from sentence_transformers import SentenceTransformer, CrossEncoder
from qdrant_client import QdrantClient


BASE_DIR = Path(__file__).resolve().parent

DB_PATH = BASE_DIR.parent / "day-08-pdf-ingestion" / "qdrant_db"

COLLECTION = "manuals_heading"


def tokenize(text):
    return regex.findall(r"[\p{L}\p{M}\p{N}]+", text.lower())


class HybridRetriever:

    def __init__(self):

        if not DB_PATH.exists():
            raise FileNotFoundError("Day 8 Qdrant database not found")

        self.client = QdrantClient(path=str(DB_PATH))

        print("Loading embedding model...")

        self.model = SentenceTransformer(
            "sentence-transformers/all-MiniLM-L6-v2",
            device="cpu"
        )

        print("Loading cross-encoder reranker...")

        self.reranker = CrossEncoder(
            "cross-encoder/mmarco-mMiniLMv2-L12-H384-v1",
            device="cpu"
        )

        self.documents = {}
        offset = None

        while True:

            points, offset = self.client.scroll(
                collection_name=COLLECTION,
                limit=100,
                offset=offset,
                with_payload=True
            )

            for point in points:
                self.documents[point.id] = point.payload

            if offset is None:
                break

        self.ids = list(self.documents.keys())

        corpus = [
            tokenize(self.documents[i]["text"])
            for i in self.ids
        ]

        self.bm25 = BM25Okapi(corpus)

        print(f"Loaded {len(self.ids)} chunks")


    def dense_search(self, query, k=20):

        vector = self.model.encode(
            query,
            normalize_embeddings=True
        ).tolist()

        results = self.client.query_points(
            collection_name=COLLECTION,
            query=vector,
            limit=k
        ).points

        return [result.id for result in results]


    def bm25_search(self, query, k=20):

        scores = self.bm25.get_scores(tokenize(query))

        ranked = sorted(
            range(len(scores)),
            key=lambda i: scores[i],
            reverse=True
        )

        return [
            self.ids[i]
            for i in ranked
            if scores[i] > 0
        ][:k]


    def rrf(self, dense_ids, bm25_ids, k=20):

        scores = defaultdict(float)

        for ranking in [dense_ids, bm25_ids]:

            for rank, doc_id in enumerate(ranking, start=1):

                scores[doc_id] += 1 / (60 + rank)

        ranked = sorted(
            scores,
            key=scores.get,
            reverse=True
        )

        return ranked[:k]


    def hybrid_search(self, query):

        dense = self.dense_search(query)

        bm25 = self.bm25_search(query)

        return self.rrf(dense, bm25)


    def rerank(self, query, candidate_ids, k=5):

        pairs = [
            (query, self.documents[i]["text"])
            for i in candidate_ids
        ]

        scores = self.reranker.predict(
            pairs,
            batch_size=8,
            show_progress_bar=False
        )

        ranked = sorted(
            zip(candidate_ids, scores),
            key=lambda item: float(item[1]),
            reverse=True
        )

        return [doc_id for doc_id, score in ranked[:k]]


    def close(self):
        self.client.close()


if __name__ == "__main__":

    engine = HybridRetriever()

    try:

        while True:

            query = input("\nEnter question (or exit): ")

            if query.strip().lower() == "exit":
                break

            if not query.strip():
                continue

            hybrid = engine.hybrid_search(query)

            results = engine.rerank(query, hybrid)

            for rank, doc_id in enumerate(results, start=1):

                doc = engine.documents[doc_id]

                print(f"\nRank {rank}")
                print(doc["text"])
                print(f"Source: {doc['source']}")
                print(f"Page: {doc['page']}")

    finally:
        engine.close()