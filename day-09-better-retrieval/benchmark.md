# Day 9 - Retrieval Benchmark

Day 8 heading-based hit-rate@3: 90% (English queries).

Day 9 comparison uses the same 10 mixed-language queries for all methods.

| Method | Hit-rate@3 | Hit-rate@5 |
|---|---:|---:|
| Dense baseline | 60.00% | 70.00% |
| Hybrid RRF | 80.00% | 80.00% |
| Hybrid + Reranker | 90.00% | 90.00% |

## Individual Results (Top 5)

| Test | Query | Dense | Hybrid | Reranked |
|---|---|---|---|---|
| 1 | Motor ஏன் அதிகமாக சூடாகிறது? | HIT | HIT | HIT |
| 2 | Why is the pump losing pressure? | HIT | HIT | HIT |
| 3 | Machine failure முன்கூட்டியே எப்படி கண்டறிவது? | MISS | MISS | HIT |
| 4 | Why does the conveyor belt slip? | HIT | HIT | HIT |
| 5 | Circuit breaker ஏன் trip ஆகிறது? | HIT | HIT | HIT |
| 6 | Which sensor detects mechanical vibrations? | HIT | HIT | HIT |
| 7 | Sensor accuracy எப்படி check செய்வது? | HIT | HIT | HIT |
| 8 | How to identify the root cause of equipment failure? | MISS | HIT | HIT |
| 9 | Equipment repair செய்ய சராசரி நேரம் என்ன? | MISS | MISS | MISS |
| 10 | What is a virtual representation of a physical machine? | HIT | HIT | HIT |