# Parser scores with confidence intervals

Generated 2026-12-01 04:57 UTC by `scripts/ci_gold.py`, 10,000 bootstrap resamples, seed 2026. Same sets, parsers and scoring as
[`parser-eval.md`](parser-eval.md); Spark and Glimmer answers come from the cache that
run wrote, and the tagger is tagger (round 248). Intervals are 95% percentile bootstrap
over transmissions; item F1 is recomputed (micro) in every resample.

## ATCO2 set 2, blind (n = 263)

| Parser | Exact [95% CI] | Item F1 [95% CI] | Callsign [95% CI] |
|---|---|---|---|
| rule-based | 34.6 [28.9, 40.3] | 86.6 [81.5, 91.3] | 35.7 [30.0, 41.4] |
| tagger (round 248) | 80.2 [75.3, 85.2] | 91.7 [88.0, 95.2] | 86.3 [82.1, 90.1] |
| Muse Spark | 85.2 [81.0, 89.4] | 90.5 [86.4, 93.9] | 95.1 [92.4, 97.3] |
| Glimmer 30B, fine-tuned | 86.3 [82.1, 90.5] | 92.1 [88.4, 95.4] | 92.8 [89.4, 95.8] |

Paired differences (row parser minus column parser), 95% paired bootstrap
interval, and exact McNemar p for exact match and callsign (discordant counts
in brackets: first parser right only / second right only).

| A vs B | Δ exact [CI] | Δ item F1 [CI] | Δ callsign [CI] | McNemar exact | McNemar callsign |
|---|---|---|---|---|---|
| rule-based vs tagger (round 248) | -45.6 [-52.9, -38.0] | -5.1 [-11.1, +0.6] | -50.6 [-57.4, -43.7] | p = 2.55e-25 (15/135) | p = 2.7e-31 (10/143) |
| rule-based vs Muse Spark | -50.6 [-57.4, -43.7] | -3.9 [-9.1, +1.3] | -59.3 [-65.4, -53.2] | p = 1.48e-32 (8/141) | p = 1.76e-44 (2/158) |
| rule-based vs Glimmer 30B, fine-tuned | -51.7 [-58.6, -44.5] | -5.5 [-11.1, -0.2] | -57.0 [-63.5, -50.6] | p = 5.73e-31 (12/148) | p = 1.4e-40 (4/154) |
| tagger (round 248) vs Muse Spark | -4.9 [-10.6, +1.1] | +1.2 [-3.3, +5.9] | -8.7 [-13.3, -4.2] | p = 0.136 (26/39) | p = 0.000431 (9/32) |
| tagger (round 248) vs Glimmer 30B, fine-tuned | -6.1 [-10.6, -1.9] | -0.4 [-5.2, +4.3] | -6.5 [-9.9, -3.4] | p = 0.0113 (10/26) | p = 0.000221 (2/19) |
| Muse Spark vs Glimmer 30B, fine-tuned | -1.1 [-6.8, +4.2] | -1.6 [-6.7, +3.0] | +2.3 [-1.5, +6.1] | p = 0.784 (25/28) | p = 0.327 (16/10) |

## Prague (UWB-ATCC), held-out half (n = 138)

| Parser | Exact [95% CI] | Item F1 [95% CI] | Callsign [95% CI] |
|---|---|---|---|
| rule-based | 67.4 [59.4, 74.6] | 87.4 [81.1, 93.0] | 76.8 [69.6, 84.1] |
| tagger (round 248) | 90.6 [85.5, 94.9] | 97.2 [94.7, 99.1] | 94.2 [89.9, 97.8] |
| Muse Spark | 87.7 [81.9, 92.8] | 95.7 [92.5, 98.2] | 94.2 [89.9, 97.8] |
| Glimmer 30B, fine-tuned | 92.0 [87.7, 96.4] | 95.1 [90.8, 98.6] | 97.1 [94.2, 99.3] |

Paired differences (row parser minus column parser), 95% paired bootstrap
interval, and exact McNemar p for exact match and callsign (discordant counts
in brackets: first parser right only / second right only).

| A vs B | Δ exact [CI] | Δ item F1 [CI] | Δ callsign [CI] | McNemar exact | McNemar callsign |
|---|---|---|---|---|---|
| rule-based vs tagger (round 248) | -23.2 [-31.9, -14.5] | -9.7 [-16.2, -3.9] | -17.4 [-25.4, -9.4] | p = 1.83e-06 (7/39) | p = 3.86e-05 (5/29) |
| rule-based vs Muse Spark | -20.3 [-29.7, -11.6] | -8.2 [-13.9, -3.4] | -17.4 [-26.1, -8.7] | p = 4.06e-05 (9/37) | p = 0.000182 (8/32) |
| rule-based vs Glimmer 30B, fine-tuned | -24.6 [-33.3, -15.9] | -7.7 [-14.0, -2.0] | -20.3 [-28.3, -13.0] | p = 3.1e-07 (6/40) | p = 7.66e-07 (3/31) |
| tagger (round 248) vs Muse Spark | +2.9 [-2.9, +8.7] | +1.5 [-1.3, +4.4] | +0.0 [-5.1, +5.1] | p = 0.481 (11/7) | p = 1 (6/6) |
| tagger (round 248) vs Glimmer 30B, fine-tuned | -1.4 [-5.8, +2.9] | +2.0 [-1.5, +6.4] | -2.9 [-5.8, -0.7] | p = 0.754 (4/6) | p = 0.125 (0/4) |
| Muse Spark vs Glimmer 30B, fine-tuned | -4.3 [-10.9, +2.2] | +0.5 [-3.9, +5.4] | -2.9 [-7.2, +1.4] | p = 0.286 (8/14) | p = 0.344 (3/7) |

A difference whose interval contains 0, or whose McNemar p is above 0.05, is not
established on this set. Six pairs are compared per set, so for a family-wise 5% level
use p < 0.05 / 6 ≈ 0.0083 (Bonferroni).
