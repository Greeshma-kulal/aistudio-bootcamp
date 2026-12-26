# Day 09 - Better Retrieval

## Objective
Improve document retrieval using BM25, dense search,
Reciprocal Rank Fusion and cross-encoder reranking.

## Implementation
- Dense search using Qdrant
- BM25 keyword search
- Hybrid retrieval using RRF
- Cross-encoder reranking from top 20 to top 5
- 10 mixed Tamil and English test queries

## Prerequisite
Complete Day 8 PDF ingestion to generate the Qdrant database.

## Execution
pip install -r requirements.txt

python benchmark.py

python retrieval.py

## Results
See benchmark.md.

## Output Screenshots

### Retrieval Benchmark
![Benchmark Results](screenshots/benchmark.png)

### Hybrid Search and Reranking
![Retrieval Results](screenshots/retrieval.png)