import os
import csv
import re
import json
import math
import time
import asyncio
import argparse
from pathlib import Path
from statistics import mean

import instructor
from openai import AsyncOpenAI
from langfuse import get_client

from ragas.llms import llm_factory
from ragas.embeddings.huggingface_provider import HuggingFaceEmbeddings

from ragas.metrics.collections import (
    Faithfulness,
    AnswerRelevancy,
    ContextPrecision
)

from rag_observed import GroundedRAG


BASE = Path(__file__).resolve().parent

METRICS = [
    "Faithfulness",
    "Answer relevancy",
    "Context precision"
]

parser = argparse.ArgumentParser()

parser.add_argument(
    "--mode",
    choices=["smoke", "baseline", "fix"],
    default="baseline"
)

args = parser.parse_args()

with open(
    BASE / "golden_set.csv",
    encoding="utf-8"
) as f:
    dataset = list(csv.DictReader(f))


def average(rows, metric):

    values = [
        row["scores"][metric]
        for row in rows
        if row["scores"][metric] is not None
    ]

    return mean(values) if values else None


def formatted(value):

    return f"{value:.4f}" if value is not None else "N/A"


async def calculate(metric, **kwargs):

    try:

        result = await metric.ascore(**kwargs)

        value = float(result.value)

        return value if math.isfinite(value) else None

    except Exception as error:

        print("Metric error:", type(error).__name__)

        return None


async def main():

    langfuse = get_client()

    if not langfuse.auth_check():
        raise RuntimeError("Check your Langfuse credentials")

    print("Langfuse connected successfully")

    judge_client = AsyncOpenAI(
        api_key=os.environ["GROQ_API_KEY"],
        base_url="https://api.groq.com/openai/v1"
    )

    judge = llm_factory(
        os.getenv("RAG_MODEL", "openai/gpt-oss-20b"),
        client=judge_client,
        mode=instructor.Mode.JSON
    )

    embeddings = HuggingFaceEmbeddings(
        model="sentence-transformers/all-MiniLM-L6-v2",
        device="cpu"
    )

    faithfulness = Faithfulness(llm=judge)

    relevance = AnswerRelevancy(
        llm=judge,
        embeddings=embeddings
    )

    precision = ContextPrecision(llm=judge)

    rag = GroundedRAG()

    baseline_path = BASE / "baseline_results.json"

    selected = dataset
    weakest = None
    baseline = []

    if args.mode == "smoke":
        selected = dataset[:2]

    elif args.mode == "fix":

        baseline = json.loads(
            baseline_path.read_text(encoding="utf-8")
        )

        averages = {
            metric: average(baseline, metric)
            for metric in METRICS
        }

        available = {
            key: value
            for key, value in averages.items()
            if value is not None
        }

        if not available:
            raise RuntimeError("No valid baseline scores")

        weakest = min(available, key=available.get)

        rag.fix = weakest

        # Demonstrate the fix on five weakest scored cases
        ranked = sorted(
            [
                row for row in baseline
                if row["scores"][weakest] is not None
            ],
            key=lambda row: row["scores"][weakest]
        )

        ids = {row["id"] for row in ranked[:5]}

        selected = [
            row for row in dataset
            if row["id"] in ids
        ]

        print("Weakest metric:", weakest)

    results = []

    try:

        if args.mode == "baseline":
            saved_path = BASE / "baseline_results.json"
            if saved_path.exists():
                results = json.loads(saved_path.read_text(encoding="utf-8"))
                completed = {
                    row["id"] for row in results
                    if row["status"] == "answered"
                    and all(s is not None for s in row["scores"].values())
                }
                selected = [
                    row for row in selected
                    if row["id"] not in completed
                ]
                print(f"Skipping {len(completed)} completed questions")

        for index, row in enumerate(selected, start=1):

            question = row["question"]

            reference = row["expected_answer"]

            with langfuse.start_as_current_observation(
                name=f"day11-{args.mode}",
                as_type="span",
                input={"question": question}
            ) as trace:

                start = time.perf_counter()

                result = rag.answer(question)

                latency = round(
                    (time.perf_counter() - start) * 1000, 2
                )

                answer = result["answer"]

                # Remove citation metadata for answer scoring
                response = re.sub(
                    r"\s*\[[^\]]+\.pdf,\s*page\s*\d+\]$",
                    "",
                    answer
                )

                contexts = [
                    source["text"]
                    for source in rag.last_sources
                ]

                scores = {
                    metric: None
                    for metric in METRICS
                }

                if result["status"] == "answered":

                    scores["Faithfulness"] = await calculate(
                        faithfulness,
                        user_input=question,
                        response=response,
                        retrieved_contexts=contexts
                    )

                    scores["Answer relevancy"] = await calculate(
                        relevance,
                        user_input=question,
                        response=response
                    )

                if contexts and result["status"] != "error":

                    scores["Context precision"] = await calculate(
                        precision,
                        user_input=question,
                        reference=reference,
                        retrieved_contexts=contexts
                    )

                record = {
                    "id": row["id"],
                    "question": question,
                    "status": result["status"],
                    "answer": answer,
                    "scores": scores,
                    "latency_ms": latency,
                    "tokens": rag.last_usage
                }

                results = [
                    item for item in results
                    if item["id"] != record["id"]
                ]
                results.append(record)

                trace.update(
                    output=record,
                    metadata={
                        "strategy": rag.fix,
                        "retrieved_contexts": contexts,
                        "latency_ms": latency,
                        "token_usage": rag.last_usage
                    }
                )

                print(
                    f"[{index}/{len(selected)}]",
                    question
                )

                print(
                    result["status"],
                    scores
                )

            if args.mode != "smoke":

                output_path = BASE / (
                    "baseline_results.json"
                    if args.mode == "baseline"
                    else "fix_results.json"
                )

                output_path.write_text(
                    json.dumps(results, indent=2),
                    encoding="utf-8"
                )

            if result["status"] == "error" and "RateLimitError" in answer:
                print("Rate limit reached. Progress saved.")
                break

            await asyncio.sleep(30)

    finally:

        rag.close()
        langfuse.flush()
        await judge_client.close()

    if args.mode == "smoke":

        print("Smoke test completed")
        return

    if args.mode == "baseline":

        baseline = results

    report = [
        "# Day 11 - Evaluation Report",
        "",
        f"Questions evaluated: {len(baseline)}",
        "",
        "| RAGAS metric | Baseline score | Valid scores |",
        "|---|---:|---:|"
    ]

    for metric in METRICS:

        score = average(baseline, metric)

        count = sum(
            row["scores"][metric] is not None
            for row in baseline
        )

        report.append(
            f"| {metric} | {formatted(score)} | {count} |"
        )

    answered = sum(
        row["status"] == "answered"
        for row in baseline
    )

    report.extend([
        "",
        f"Answer coverage: {answered}/{len(baseline)}",
        "",
        "N/A indicates missing or unavailable metric scores."
    ])

    available = {
        metric: average(baseline, metric)
        for metric in METRICS
        if average(baseline, metric) is not None
    }

    if available:

        weakest = min(available, key=available.get)

        fixes = {
            "Faithfulness":
                "Require the complete supporting answer text.",
            "Answer relevancy":
                "Strengthen the prompt to select a complete, directly relevant answer.",
            "Context precision":
                "Reduce the reranked context limit from five to two."
        }

        report.extend([
            "",
            "## Weakest Metric",
            "",
            f"{weakest}: {formatted(available[weakest])}",
            "",
            f"Proposed fix: {fixes[weakest]}"
        ])

        if args.mode == "fix":

            ids = {row["id"] for row in results}

            matched = [
                row for row in baseline
                if row["id"] in ids
            ]

            report.extend([
                "",
                "## Improvement Experiment",
                "",
                f"Retested {len(results)} selected weak cases.",
                "",
                "| Metric | Before | After |",
                "|---|---:|---:|"
            ])

            for metric in METRICS:

                # Compare only paired valid scores
                after_by_id = {
                    row["id"]: row for row in results
                }

                paired = [
                    row for row in matched
                    if row["scores"][metric] is not None
                    and after_by_id[row["id"]]["scores"][metric] is not None
                ]

                paired_after = [
                    after_by_id[row["id"]]
                    for row in paired
                ]

                report.append(
                    f"| {metric} | "
                    f"{formatted(average(paired, metric))} | "
                    f"{formatted(average(paired_after, metric))} |"
                )

            report.append(
                "\\nThis targeted experiment does not establish "
                "improvement across the entire dataset."
            )

    (BASE / "eval_report.md").write_text(
        "\n".join(report),
        encoding="utf-8"
    )

    print("\nEvaluation report saved")


asyncio.run(main())