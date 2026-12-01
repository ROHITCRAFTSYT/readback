# Tagger training

Readback's own clearance parser, a small BiLSTM tagger (`src/readback/tagger`), trains
itself here on synthetic radio traffic and is checked against hand-labeled real
transmissions it never trains on. This page is rewritten after every round by
`scripts/train_tagger.py`; the live dashboard is the Training tab of
`uv run readback-ui`.

- **State:** optimal, round 7159, level 4 (stress: every kind of noise at once)
- **Champion:** round 4138
- **Trained for:** 318.2 h on 140,110,696 examples (started 2026-10-27, updated 2026-12-01 04:24 UTC)

## Champion vs the rule-based parser

| Test | Tagger exact | Rules exact | Tagger item F1 | Rules item F1 |
|---|---|---|---|---|
| **Blind: ATCO2 set 2, 7 airports** (n=263) | 83.7% | 34.6% | 92.5% | 86.6% |
| ATCO2 set 1 (retired, not blind) (n=265) | 85.3% | 36.6% | 93.5% | 85.4% |
| Real radio, held-out half (n=138) | 89.1% | 67.4% | 97.6% | 87.4% |
| Real radio, dev half (n=149) | 89.3% | 78.5% | 96.5% | 86.3% |
| Synthetic level 4 (n=2000) | 98.1% | 16.1% | 99.6% | 67.3% |

*Exact*: callsign and every item right. *Item F1*: over (kind, value) pairs. The real
transmissions are 287 UWB-ATCC clips from Prague, labeled by hand (`data/gold/`); the held-out half never influences training.

The **blind** test is 263 ATCO2 transmissions (LSGS, LSZB, LKPR, LSZH, YSSY, LZIB, LKTB),
labeled by hand and frozen on 2026-10-27 before any parser saw them. The
generator was written without them and is never changed because of them, so this
is the honest estimate of accuracy on unseen radio. The labels stay local (ATCO2
terms); `data/gold/atco2-blind-2.manifest.json` holds their hash.
Generator changed since the freeze: **yes**, now v4, from synthetic validation mistakes only (see the README and git history).

ATCO2 set 1 was the first blind set. Labeling it showed what the generator was
missing, so generator v3 was written after it and it is no longer blind. It is
still scored, as a check on those changes, and is never trained on.

## Levels

1. standard phraseology: passed in round 1
2. everyday variation: passed in round 2
3. real radio: cut-offs, hesitations, misheard words: passed in round 384
4. stress: every kind of noise at once: current

## Current focus

Practice is weighted toward what the champion got wrong in its last probe:

- `kind:cleared_to_land` ×1.57
- `kind:hold_short` ×1.47
- `kind:frequency` ×1.38
- `noise:truncate` ×1.26
- `noise:greeting` ×1.25
- `kind:line_up` ×1.23
- `noise:hesitation` ×1.21
- `kind:cleared_for_takeoff` ×1.18

## Daily fresh checks

A new date-seeded level-3 test set every day, plus the real transmissions.

| Date | Champion round | Synthetic exact | Real (held-out) item F1 | Blind item F1 |
|---|---|---|---|---|
| 2026-11-18 | 1233 | 98.3% | 98.1% | 93.3% |
| 2026-11-19 | 1233 | 98.2% | 98.1% | 93.3% |
| 2026-11-20 | 4138 | 98.4% | 97.6% | 92.5% |
| 2026-11-21 | 4138 | 98.3% | 97.6% | 92.5% |
| 2026-11-22 | 4138 | 98.8% | 97.6% | 92.5% |
| 2026-11-23 | 4138 | 98.7% | 97.6% | 92.5% |
| 2026-11-24 | 4138 | 99.1% | 97.6% | 92.5% |
| 2026-11-25 | 4138 | 98.5% | 97.6% | 92.5% |
| 2026-11-26 | 4138 | 98.1% | 97.6% | 92.5% |
| 2026-11-27 | 4138 | 98.8% | 97.6% | 92.5% |
| 2026-11-28 | 4138 | 99.0% | 97.6% | 92.5% |
| 2026-11-29 | 4138 | 98.5% | 97.6% | 92.5% |
| 2026-11-30 | 4138 | 98.0% | 97.6% | 92.5% |
| 2026-12-01 | 4138 | 98.6% | 97.6% | 92.5% |

## Recent rounds

| Round | Level | Candidate exact | Real dev F1 | Promoted | Note |
|---|---|---|---|---|---|
| 7159 | 4 | 97.7% | 97.5% |  |  |
| 7158 | 4 | 97.6% | 98.0% |  |  |
| 7157 | 4 | 97.7% | 96.5% |  |  |
| 7156 | 4 | 97.5% | 95.1% |  |  |
| 7155 | 4 | 97.6% | 96.1% |  |  |
| 7154 | 4 | 97.4% | 96.6% |  |  |
| 7153 | 4 | 97.7% | 97.0% |  |  |
| 7152 | 4 | 97.8% | 97.0% |  |  |
| 7151 | 4 | 97.5% | 95.6% |  |  |
| 7150 | 4 | 97.7% | 96.1% |  |  |
| 7149 | 4 | 97.6% | 98.0% |  |  |
| 7148 | 4 | 97.8% | 97.0% |  |  |
| 7147 | 4 | 97.8% | 96.5% |  |  |
| 7146 | 4 | 97.6% | 95.6% |  |  |
| 7145 | 4 | 97.5% | 95.1% |  |  |
