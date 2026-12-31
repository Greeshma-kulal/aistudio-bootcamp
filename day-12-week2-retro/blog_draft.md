
# Building and Evaluating a RAG System

During Week 2 of my AI Studio Bootcamp, I built
a Retrieval-Augmented Generation (RAG) pipeline
for industrial equipment maintenance FAQs.

I started with Sentence Transformers and Qdrant
for semantic search, achieving a 90% hit-rate@3.
I then implemented PDF ingestion and compared
fixed-size and heading-based chunking strategies.

To improve retrieval, I combined BM25 and dense
search using Reciprocal Rank Fusion and added
a cross-encoder reranker.

I also implemented grounded answers with source
citations, PII masking and prompt injection
guardrails.

Finally, I evaluated 30 questions using RAGAS
and monitored the pipeline through Langfuse.

## Evaluation Results

- Faithfulness: 96.67%
- Answer relevancy: 60.75%
- Context precision: 99.72%

API rate limits were a major challenge, which
I handled through delays and resumable evaluation.
A prompt modification was tested but did not
improve answer relevancy.

This experience helped me understand how to build,
evaluate and monitor a reliable RAG application.
