# Day 07 - Semantic FAQ Search

## Objective
Implement semantic search over 50 industrial equipment FAQs
using sentence embeddings and a vector database.

## Technologies
- Python
- Sentence Transformers
- Qdrant
- Cosine Similarity

## Installation
pip install -r requirements.txt

## Execution
1. python generate_data.py
2. python embed.py
3. python search.py
4. python evaluate.py

## Evaluation
10 test questions evaluated using hit-rate@3.

## Dataset
50 demonstration industrial maintenance FAQs.