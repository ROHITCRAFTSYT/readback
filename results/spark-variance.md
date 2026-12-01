# Muse Spark run-to-run variance on the blind ATCO2 set

Generated 2026-12-01 05:48 UTC by `scripts/spark_variance.py`: 5 uncached runs of muse-spark-1.3
on the 263 blind transmissions, default sampling, reference transcripts, same
`tidy` and scoring as [`parser-eval.md`](parser-eval.md).

| | Exact | Item F1 | Callsign |
|---|---|---|---|
| run 1 | 87.1 | 92.5 | 94.3 |
| run 2 | 87.5 | 92.9 | 94.3 |
| run 3 | 86.7 | 91.3 | 95.4 |
| run 4 | 86.3 | 91.9 | 94.3 |
| run 5 | 87.5 | 93.0 | 94.7 |
| **mean ± SD (range)** | 87.0 ± 0.5 (86.3–87.5) | 92.3 ± 0.7 (91.3–93.0) | 94.6 ± 0.5 (94.3–95.4) |
| published run (cache) | 85.2 | 90.5 | 95.1 |

- All 5 runs give the identical clearance for 88.6% of transmissions.
- Exactly right in every run: 81.7%; in no run: 8.0%; in some runs only: 10.3%.
