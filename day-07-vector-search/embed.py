import json
from sentence_transformers import SentenceTransformer
from qdrant_client import QdrantClient, models

with open("faqs.json", encoding="utf-8") as f:
    faqs = json.load(f)

print("Loading embedding model...")

model = SentenceTransformer(
    "sentence-transformers/all-MiniLM-L6-v2",
    device="cpu"
)

questions = [faq["question"] for faq in faqs]

embeddings = model.encode(
    questions,
    normalize_embeddings=True
)

client = QdrantClient(path="qdrant_db")

if not client.collection_exists("faqs"):
    client.create_collection(
        collection_name="faqs",
        vectors_config=models.VectorParams(
            size=embeddings.shape[1],
            distance=models.Distance.COSINE
        )
    )

points = [
    models.PointStruct(
        id=faq["id"],
        vector=embedding.tolist(),
        payload=faq
    )
    for faq, embedding in zip(faqs, embeddings)
]

client.upsert(
    collection_name="faqs",
    points=points,
    wait=True
)

print("Embedding dimensions:", embeddings.shape[1])
print("FAQs stored:", client.count("faqs", exact=True).count)
print("Embeddings successfully stored in Qdrant!")

client.close()