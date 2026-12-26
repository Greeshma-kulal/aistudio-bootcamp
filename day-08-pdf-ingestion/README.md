# Day 08 - PDF Ingestion and Chunking

## Objective
Process three PDF manuals and compare two chunking strategies.

## Strategies
- Fixed-size chunking: 450 characters with 80-character overlap.
- Heading-based chunking.

## Technologies
- Python
- PyMuPDF
- Sentence Transformers
- Qdrant

## Execution
pip install -r requirements.txt

python generate_pdfs.py

python -m ingest --strategy both

## Evaluation
Both strategies are evaluated using the same 10 test queries.

Results are available in comparison.md.

## Dataset
Three demonstration PDFs generated using Day 7 FAQs.