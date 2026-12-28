# Tagger training

Readback's own clearance parser, a small BiLSTM tagger (`src/readback/tagger`), trains
itself here on synthetic radio traffic and is checked against hand-labeled real
transmissions it never trains on. This page is rewritten after every round by
`scripts/train_tagger.py`; the live dashboard is the Training tab of
`uv run readback-ui`.

- **State:** optimal, round 16439, level 4 (stress: every kind of noise at once)
- **Champion:** round 14189
- **Trained for:** 704.7 h on 321,593,770 examples (started 2026-10-27, updated 2026-12-28 17:25 UTC)

## Champion vs the rule-based parser

| Test | Tagger exact | Rules exact | Tagger item F1 | Rules item F1 |
|---|---|---|---|---|
| **Blind: ATCO2 set 2, 7 airports** (n=263) | 84.0% | 34.6% | 92.4% | 86.6% |
| ATCO2 set 1 (retired, not blind) (n=265) | 85.7% | 36.6% | 94.7% | 85.4% |
| Real radio, held-out half (n=138) | 89.1% | 67.4% | 97.6% | 87.4% |
| Real radio, dev half (n=149) | 89.3% | 78.5% | 95.6% | 86.3% |
| Synthetic level 4 (n=2000) | 98.2% | 16.1% | 99.6% | 67.3% |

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

- `kind:hold_short` ×1.91
- `kind:cleared_for_takeoff` ×1.72
- `kind:direct_to` ×1.57
- `kind:runway` ×1.48
- `noise:truncate` ×1.47
- `kind:cleared_to_land` ×1.34
- `kind:frequency` ×1.17
- `noise:repeat` ×1.16

## Daily fresh checks

A new date-seeded level-3 test set every day, plus the real transmissions.

| Date | Champion round | Synthetic exact | Real (held-out) item F1 | Blind item F1 |
|---|---|---|---|---|
| 2026-12-15 | 12548 | 98.2% | 97.6% | 93.3% |
| 2026-12-16 | 12548 | 98.4% | 97.6% | 93.3% |
| 2026-12-17 | 12548 | 97.8% | 97.6% | 93.3% |
| 2026-12-18 | 12548 | 98.5% | 97.6% | 93.3% |
| 2026-12-19 | 12548 | 98.0% | 97.6% | 93.3% |
| 2026-12-20 | 12548 | 98.0% | 97.6% | 93.3% |
| 2026-12-21 | 12548 | 98.6% | 97.6% | 93.3% |
| 2026-12-22 | 14189 | 98.7% | 97.6% | 92.4% |
| 2026-12-23 | 14189 | 98.9% | 97.6% | 92.4% |
| 2026-12-24 | 14189 | 98.0% | 97.6% | 92.4% |
| 2026-12-25 | 14189 | 98.3% | 97.6% | 92.4% |
| 2026-12-26 | 14189 | 98.4% | 97.6% | 92.4% |
| 2026-12-27 | 14189 | 98.3% | 97.6% | 92.4% |
| 2026-12-28 | 14189 | 98.8% | 97.6% | 92.4% |

## Recent rounds

| Round | Level | Candidate exact | Real dev F1 | Promoted | Note |
|---|---|---|---|---|---|
| 16439 | 4 | 97.7% | 96.0% |  |  |
| 16438 | 4 | 97.5% | 97.0% |  |  |
| 16437 | 4 | 97.5% | 96.5% |  |  |
| 16436 | 4 | 97.9% | 95.1% |  |  |
| 16435 | 4 | 97.8% | 96.5% |  |  |
| 16434 | 4 | 97.9% | 96.5% |  |  |
| 16433 | 4 | 97.9% | 97.0% |  |  |
| 16432 | 4 | 97.7% | 96.5% |  |  |
| 16431 | 4 | 97.7% | 97.0% |  |  |
| 16430 | 4 | 97.8% | 96.0% |  |  |
| 16429 | 4 | 97.6% | 98.5% |  |  |
| 16428 | 4 | 98.0% | 97.0% |  |  |
| 16427 | 4 | 97.9% | 96.0% |  |  |
| 16426 | 4 | 97.5% | 96.5% |  |  |
| 16425 | 4 | 97.5% | 95.1% |  |  |
