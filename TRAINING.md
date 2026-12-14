# Tagger training

Readback's own clearance parser, a small BiLSTM tagger (`src/readback/tagger`), trains
itself here on synthetic radio traffic and is checked against hand-labeled real
transmissions it never trains on. This page is rewritten after every round by
`scripts/train_tagger.py`; the live dashboard is the Training tab of
`uv run readback-ui`.

- **State:** optimal, round 12767, level 4 (stress: every kind of noise at once)
- **Champion:** round 12548
- **Trained for:** 535.1 h on 249,803,542 examples (started 2026-10-27, updated 2026-12-14 16:15 UTC)

## Champion vs the rule-based parser

| Test | Tagger exact | Rules exact | Tagger item F1 | Rules item F1 |
|---|---|---|---|---|
| **Blind: ATCO2 set 2, 7 airports** (n=263) | 85.2% | 34.6% | 93.3% | 86.6% |
| ATCO2 set 1 (retired, not blind) (n=265) | 87.2% | 36.6% | 95.4% | 85.4% |
| Real radio, held-out half (n=138) | 89.1% | 67.4% | 97.6% | 87.4% |
| Real radio, dev half (n=149) | 89.9% | 78.5% | 95.5% | 86.3% |
| Synthetic level 4 (n=2000) | 98.2% | 16.1% | 99.5% | 67.3% |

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

- `kind:cleared_for_takeoff` ×1.94
- `kind:direct_to` ×1.47
- `noise:correction` ×1.44
- `kind:cleared_to_land` ×1.39
- `kind:hold_short` ×1.39
- `noise:truncate` ×1.24
- `noise:hesitation` ×1.11
- `kind:frequency` ×1.07

## Daily fresh checks

A new date-seeded level-3 test set every day, plus the real transmissions.

| Date | Champion round | Synthetic exact | Real (held-out) item F1 | Blind item F1 |
|---|---|---|---|---|
| 2026-12-01 | 4138 | 98.6% | 97.6% | 92.5% |
| 2026-12-02 | 4138 | 98.7% | 97.6% | 92.5% |
| 2026-12-03 | 4138 | 98.5% | 97.6% | 92.5% |
| 2026-12-04 | 4138 | 99.1% | 97.6% | 92.5% |
| 2026-12-05 | 4138 | 98.4% | 97.6% | 92.5% |
| 2026-12-06 | 4138 | 98.6% | 97.6% | 92.5% |
| 2026-12-07 | 4138 | 98.2% | 97.6% | 92.5% |
| 2026-12-08 | 4138 | 97.9% | 97.6% | 92.5% |
| 2026-12-09 | 4138 | 98.5% | 97.6% | 92.5% |
| 2026-12-10 | 4138 | 98.5% | 97.6% | 92.5% |
| 2026-12-11 | 4138 | 98.5% | 97.6% | 92.5% |
| 2026-12-12 | 4138 | 98.4% | 97.6% | 92.5% |
| 2026-12-13 | 4138 | 98.4% | 97.6% | 92.5% |
| 2026-12-14 | 4138 | 98.7% | 97.6% | 92.5% |

## Recent rounds

| Round | Level | Candidate exact | Real dev F1 | Promoted | Note |
|---|---|---|---|---|---|
| 12767 | 4 | 97.6% | 96.5% |  |  |
| 12766 | 4 | 97.4% | 98.0% |  |  |
| 12765 | 4 | 97.7% | 96.0% |  |  |
| 12764 | 4 | 97.5% | 98.5% |  |  |
| 12763 | 4 | 97.6% | 96.5% |  |  |
| 12762 | 4 | 97.5% | 96.5% |  |  |
| 12761 | 4 | 97.8% | 97.0% |  |  |
| 12760 | 4 | 97.7% | 96.0% |  |  |
| 12759 | 4 | 97.5% | 96.5% |  |  |
| 12758 | 4 | 97.5% | 96.5% |  |  |
| 12757 | 4 | 97.7% | 96.5% |  |  |
| 12756 | 4 | 97.7% | 96.0% |  |  |
| 12755 | 4 | 97.6% | 98.5% |  |  |
| 12754 | 4 | 97.7% | 97.0% |  |  |
| 12753 | 4 | 97.7% | 97.5% |  |  |
