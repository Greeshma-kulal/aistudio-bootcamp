
## Evaluation Results

| Metric | Baseline Score |
|---|---:|
| Faithfulness | 96.67% |
| Answer Relevancy | 60.75% |
| Context Precision | 99.72% |
| Answer Coverage | 30/30 |

Answer relevancy was identified as the weakest metric.
A modified prompt was tested on three cases but did not
improve relevancy.

API rate limits were handled using delays and resumable evaluation.

## Output Screenshots

### Baseline Evaluation
![Baseline](screenshots/baseline.png)

### Improvement Experiment
![Improvement](screenshots/improvement.png)

### Langfuse Tracing
![Langfuse](screenshots/langfuse.png)
