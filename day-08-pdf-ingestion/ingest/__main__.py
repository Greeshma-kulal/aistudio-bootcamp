import argparse
import json
import re
from pathlib import Path

import pymupdf
from sentence_transformers import SentenceTransformer
from qdrant_client import QdrantClient, models


def parse_pdfs():

    pages = []
    table_count = 0

    for path in sorted(Path("manuals").glob("*.pdf")):

        with pymupdf.open(str(path)) as doc:

            for page in doc:

                tables = page.find_tables().tables
                table_count += len(tables)

                blocks = page.get_text("blocks", sort=True)
                lines = []

                for block in blocks:

                    rect = pymupdf.Rect(block[:4])

                    if any(rect.intersects(pymupdf.Rect(t.bbox))
                           for t in tables):
                        continue

                    if block[6] == 0:
                        lines.extend(block[4].splitlines())

                sections = []
                heading = "Introduction"
                content = []

                for line in lines:

                    if re.match(r"^FAQ \d+:", line):

                        if content:
                            sections.append((heading, " ".join(content)))

                        heading = line
                        content = [line]

                    else:
                        content.append(line)

                if content:
                    sections.append((heading, " ".join(content)))

                for index, table in enumerate(tables, start=1):

                    rows = [
                        " | ".join(cell or "" for cell in row)
                        for row in table.extract()
                    ]

                    sections.append(
                        (f"Table {index}", "\n".join(rows))
                    )

                pages.append({
                    "source": path.name,
                    "page": page.number + 1,
                    "sections": sections
                })

    print(f"Parsed {len(pages)} pages")
    print(f"Extracted {table_count} tables")

    return pages


def create_chunks(pages, strategy):

    chunks = []

    for page in pages:

        def add_chunk(text, headings):

            faq_ids = []

            for heading in headings:
                match = re.match(r"^FAQ (\d+):", heading)

                if match:
                    faq_ids.append(int(match.group(1)))

            chunks.append({
                "text": text,
                "source": page["source"],
                "page": page["page"],
                "section": " | ".join(headings),
                "faq_ids": faq_ids
            })

        if strategy == "heading":

            for heading, content in page["sections"]:
                add_chunk(content, [heading])

        else:

            text = ""
            spans = []

            for heading, content in page["sections"]:

                start = len(text)
                text += content
                spans.append((start, len(text), heading))
                text += "\n\n"

            size = 450
            overlap = 80
            start = 0

            while start < len(text):

                end = min(start + size, len(text))

                headings = [
                    heading for a, b, heading in spans
                    if a < end and b > start
                ]

                add_chunk(text[start:end], headings)

                if end == len(text):
                    break

                start += size - overlap

    return chunks


def normalize(text):
    return " ".join(text.lower().split())


def run_strategy(pages, strategy, model, client, tests, answers):

    chunks = create_chunks(pages, strategy)

    collection = f"manuals_{strategy}"

    embeddings = model.encode(
        [chunk["text"] for chunk in chunks],
        normalize_embeddings=True
    )

    if client.collection_exists(collection):
        client.delete_collection(collection)

    client.create_collection(
        collection_name=collection,
        vectors_config=models.VectorParams(
            size=embeddings.shape[1],
            distance=models.Distance.COSINE
        )
    )

    client.upsert(
        collection_name=collection,
        points=[
            models.PointStruct(
                id=i,
                vector=embedding.tolist(),
                payload=chunk
            )
            for i, (chunk, embedding) in enumerate(
                zip(chunks, embeddings), start=1
            )
        ],
        wait=True
    )

    hits = 0

    for test in tests:

        vector = model.encode(
            test["query"],
            normalize_embeddings=True
        ).tolist()

        results = client.query_points(
            collection_name=collection,
            query=vector,
            limit=3,
            with_payload=True
        ).points

        expected_id = test["expected_id"]
        expected_answer = normalize(answers[expected_id])

        hit = any(
            expected_id in result.payload["faq_ids"]
            and expected_answer in normalize(result.payload["text"])
            for result in results
        )

        hits += int(hit)

        print(f"{test['query']} -> {'HIT' if hit else 'MISS'}")

    hit_rate = hits / len(tests) * 100

    avg_size = sum(
        len(chunk["text"]) for chunk in chunks
    ) / len(chunks)

    print(f"\nStrategy: {strategy}")
    print(f"Total chunks: {len(chunks)}")
    print(f"Average chunk size: {avg_size:.2f} characters")
    print(f"Hit-rate@3: {hit_rate:.2f}%\n")

    return strategy, len(chunks), avg_size, hit_rate


if __name__ == "__main__":

    parser = argparse.ArgumentParser()

    parser.add_argument(
        "--strategy",
        choices=["fixed", "heading", "both"],
        default="both"
    )

    args = parser.parse_args()

    pages = parse_pdfs()

    tests = json.loads(
        Path("test_queries.json").read_text(encoding="utf-8")
    )

    faqs = json.loads(
        Path("faqs.json").read_text(encoding="utf-8")
    )

    answers = {
        faq["id"]: faq["answer"]
        for faq in faqs
    }

    model = SentenceTransformer(
        "sentence-transformers/all-MiniLM-L6-v2",
        device="cpu"
    )

    client = QdrantClient(path="qdrant_db")

    strategies = (
        ["fixed", "heading"]
        if args.strategy == "both"
        else [args.strategy]
    )

    results = []

    try:

        for strategy in strategies:

            result = run_strategy(
                pages, strategy, model,
                client, tests, answers
            )

            results.append(result)

    finally:
        client.close()

    report = [
        "# Chunking Strategy Comparison",
        "",
        "| Strategy | Total chunks | Avg chunk size (characters) | Hit-rate@3 |",
        "|---|---:|---:|---:|"
    ]

    for name, count, avg, rate in results:

        report.append(
            f"| {name} | {count} | {avg:.2f} | {rate:.2f}% |"
        )

    Path("comparison.md").write_text(
        "\n".join(report),
        encoding="utf-8"
    )

    print("Comparison saved to comparison.md")