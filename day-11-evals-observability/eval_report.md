# Day 11 - Evaluation Report

Questions evaluated: 30

| RAGAS metric | Baseline score | Valid scores |
|---|---:|---:|
| Faithfulness | 0.9667 | 30 |
| Answer relevancy | 0.6075 | 30 |
| Context precision | 0.9972 | 30 |

Answer coverage: 30/30

N/A indicates missing or unavailable metric scores.

## Weakest Metric

Answer relevancy: 0.6075

Proposed fix: Strengthen the prompt to select a complete, directly relevant answer.

## Improvement Experiment

Retested 3 selected weak cases.

| Metric | Before | After |
|---|---:|---:|
| Faithfulness | 1.0000 | 1.0000 |
| Answer relevancy | 0.1903 | 0.1616 |
| Context precision | 1.0000 | 1.0000 |
\nThis targeted experiment does not establish improvement across the entire dataset.


## Conclusion

Evaluated all 30 questions using RAGAS.
Answer relevancy was the weakest baseline metric
at 60.75%. A modified prompt was tested on three
weak cases, but it did not improve answer relevancy.
The original prompt is retained for now.

API rate limits affected the evaluation process
and limited the improvement experiment.