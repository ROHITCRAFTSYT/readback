# Tagger training

Readback's own clearance parser, a small BiLSTM tagger (`src/readback/tagger`), trains
itself here on synthetic radio traffic and is checked against hand-labeled real
transmissions it never trains on. This page is rewritten after every round by
`scripts/train_tagger.py`; the live dashboard is the Training tab of
`uv run readback-ui`.

- **State:** optimal, round 16911, level 4 (stress: every kind of noise at once)
- **Champion:** round 14189
- **Trained for:** 721.0 h on 330,820,750 examples (started 2026-10-27, updated 2026-12-31 13:46 UTC)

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

- `kind:frequency` ×1.98
- `kind:direct_to` ×1.44
- `kind:heading` ×1.41
- `noise:truncate` ×1.15
- `kind:cleared_to_land` ×1.12
- `kind:cleared_for_takeoff` ×1.11
- `kind:line_up` ×1.11
- `noise:hesitation` ×1.09

## Daily fresh checks

A new date-seeded level-3 test set every day, plus the real transmissions.

| Date | Champion round | Synthetic exact | Real (held-out) item F1 | Blind item F1 |
|---|---|---|---|---|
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
| 2026-12-29 | 14189 | 98.4% | 97.6% | 92.4% |
| 2026-12-30 | 14189 | 98.4% | 97.6% | 92.4% |
| 2026-12-31 | 14189 | 97.9% | 97.6% | 92.4% |

## Recent rounds

| Round | Level | Candidate exact | Real dev F1 | Promoted | Note |
|---|---|---|---|---|---|
| 16911 | 4 | 97.7% | 96.0% |  |  |
| 16910 | 4 | 97.8% | 97.1% |  |  |
| 16909 | 4 | 97.9% | 97.1% |  |  |
| 16908 | 4 | 97.6% | 96.5% |  |  |
| 16907 | 4 | 97.6% | 96.5% |  |  |
| 16906 | 4 | 97.8% | 97.1% |  |  |
| 16905 | 4 | 97.7% | 95.1% |  |  |
| 16904 | 4 | 97.6% | 96.1% |  |  |
| 16903 | 4 | 97.5% | 96.5% |  |  |
| 16902 | 4 | 97.7% | 95.6% |  |  |
| 16901 | 4 | 97.8% | 96.0% |  |  |
| 16900 | 4 | 97.6% | 97.1% |  |  |
| 16899 | 4 | 97.8% | 97.1% |  |  |
| 16898 | 4 | 97.5% | 97.0% |  |  |
| 16897 | 4 | 97.7% | 98.0% |  |  |
