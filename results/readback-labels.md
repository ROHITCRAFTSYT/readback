# Readback checking: flagged real pairs, hand-labeled

Generated 2026-12-01 06:05 UTC by `scripts/flagged_precision.py`. Same 441 real pairs
and 311 planted errors as [`readback-eval.md`](readback-eval.md) (seed 7). Every real pair any parser
flagged (94 in all) was read and labeled; 5 hold a genuine readback error in the transcript.

## What the flags on real pairs were

| Parser | Flagged | Real error | Unclear | callsign shortened or left out | transcript clipped | parser mistake | mispaired exchange | transcription error | False alarms per 100 pairs |
|---|---|---|---|---|---|---|---|---|---|
| rules | 9 | 4 | 1 | 0 | 0 | 3 | 0 | 1 | 0.9 |
| tagger (round 248) | 41 | 5 | 8 | 6 | 12 | 8 | 1 | 1 | 6.3 |
| Muse Spark | 74 | 4 | 7 | 18 | 32 | 11 | 1 | 1 | 14.3 |
| Glimmer 30B, fine-tuned | 44 | 4 | 6 | 7 | 9 | 14 | 3 | 1 | 7.7 |

## Precision with the labels applied

| Parser | Recall | Precision before (approx.) | Precision, strict | Precision, lenient | Genuine errors flagged |
|---|---|---|---|---|---|
| rules | 98.4% | 98.1% | 98.7% | 99.0% | 4 of 5 |
| tagger (round 248) | 98.4% | 94.4% | 95.1% | 97.5% | 5 of 5 |
| Muse Spark | 99.4% | 89.8% | 90.4% | 95.2% | 4 of 5 |
| Glimmer 30B, fine-tuned | 97.7% | 92.7% | 93.3% | 96.0% | 4 of 5 |

- *Strict*: shortened callsigns and unclear pairs count as false alarms. *Lenient*:
  shortened callsigns are left out (pilots often shorten them; ICAO asks for the full
  callsign) and unclear pairs count as genuine.
- Clipped transcripts come from how the corpus cuts transmissions. A live monitor
  hears whole transmissions, so those false alarms say more about the corpus than the
  parsers. Parser mistakes are the ones to fix.
- One labeler, from transcripts only; unclear pairs need the audio.
