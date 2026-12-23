# Synthetic evaluation and CPU benchmark

The release run used Windows 10 x64, an Intel Core i5-10210U with four cores and eight logical processors, 7.84 GiB OS-visible memory and Python 3.12.16. See the [measured JSON](benchmark.json) for package versions. All results below are from this local run.

## Retrieval and classification

| Method | Precision | Recall | F1 | P@3 | R@3 | MRR | NDCG@3 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Keyword | 0.9091 | 0.4167 | 0.5714 | 0.5000 | 0.7500 | 0.9792 | 0.7905 |
| TF-IDF | 0.8947 | 0.3542 | 0.5075 | 0.5556 | 0.8333 | 1.0000 | 0.8577 |
| Hybrid | 0.9333 | 0.2917 | 0.4444 | 0.5556 | 0.8333 | 1.0000 | 0.8577 |
| Semantic | 0.4857 | 0.7083 | 0.5763 | 0.5556 | 0.8333 | 0.9167 | 0.8166 |
| Hybrid + semantic | 0.9474 | 0.3750 | 0.5373 | 0.5556 | 0.8333 | 0.9792 | 0.8516 |

## Runtime

| Method | Mean milliseconds per resume against 16 jobs | Peak process working set in MiB |
| --- | ---: | ---: |
| Keyword | 1.511 | 106.49 |
| TF-IDF | 3.552 | 106.15 |
| Hybrid | 3.892 | 106.74 |
| Semantic | 365.339 | 592.35 |
| Hybrid + semantic | 414.841 | 592.45 |

The default Hybrid configuration combines directly inspectable coverage and cosine. TF-IDF tied it on ranking and had higher F1 at the chosen threshold. The semantic method found more same-family pairs at 50 but also returned many false positives. Hybrid's low threshold recall makes automatic exclusion particularly inappropriate.

## Protocol and leakage controls

- The [generator](../evaluation/dataset.py) defines 24 fictional profiles and 16 fictional openings across eight job families. English and Vietnamese each account for half of both sets. Seed 1729 fixes order. Each resume is compared with every job for 384 pairs, including 48 positives.
- The label is same-family membership assigned when writing the examples. It is independent of skill overlap scores. Only raw text and opaque job IDs reach the engine. Job IDs are used to join predictions back to labels after ranking. There are two relevant results for every query, so maximum Precision@3 is 2/3.
- There is no supervised training or hyperparameter search. The catalog, fixed IDF reference documents, weights, threshold of 50 and K of 3 were specified independently of the test rankings. Neither the queries nor candidate descriptions are used to fit IDF. Tests check exact skill-set separation from reference documents. The vocabulary intentionally overlaps. This is a public regression set. Future tuning requires fresh evaluation data.
- Binary micro precision, recall and F1 use the uncalibrated score threshold across all pairs. Ranking metrics average over profiles. MRR uses the first relevant rank in the entire list. NDCG@3 uses binary gain discounted by log base two of rank plus one and the ideal ordering. Stable ties follow the seeded job order. Undefined classification ratios return zero.
- Each method runs once in its own Python process. A wall-clock timer includes the first vectorizer or model load, extraction, job scoring, sorting and label lookup. It excludes interpreter startup, common engine imports, document decoding, UI, model download and final metric calculation. Windows peak working set includes imports and transient allocations. It is neither incremental memory nor total dashboard RAM. The model runs on CPU through ONNX Runtime. Job embeddings are recomputed for each query. File cache and other programs can affect measurements.
- The small dataset shares templates, skills and broad job families. Role-family relevance overlooks transferable skills, individual qualifications and real preferences. There are no hiring outcomes, independent human judgments, parser accuracy labels or fairness guarantees. This benchmark cannot establish real-world effectiveness or population-level language parity.

## Reproduce

Install the semantic extra and model as described in the [README](../README.md). Run `python -m evaluation.benchmark --semantic` from the repository root. It regenerates both [resume](../data/synthetic/resumes.jsonl) and [job](../data/synthetic/jobs.jsonl) data and writes the JSON used by the dashboard. Without the flag it benchmarks the three baseline methods. This Markdown document records the release run and is not automatically overwritten.
