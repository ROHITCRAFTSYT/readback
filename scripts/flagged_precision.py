"""True precision of readback checking, from hand labels on the flagged real pairs.

    python scripts/flagged_precision.py --tagger path/to/tagger.pt

`eval_readback.py` counts every flagged real (unmodified) pair as a false alarm, so its
precision is a lower bound. This script reads hand labels for those pairs from
results/raw/flagged-labels.csv (gitignored: it holds UWB-ATCC text) and recomputes:

- what the flags on all real pairs were: genuine readback errors, unclear, or false alarms
  by cause (callsign shortened, clipped transcript, parser mistake, mispaired exchange);
- precision on the planted-error subset, as eval_readback.py defines it, with the labels
  applied. Shortened callsigns are a policy question (ICAO asks for the full callsign, pilots
  often shorten it), so precision is given as a range: strict counts them and unclear pairs as
  false alarms, lenient leaves shortened callsigns out and counts unclear pairs as real.

Labels: REAL, AMBIG, ABBREV, CLIP, PARSE, PAIR, CORPUS. Parsers are re-run on the same pairs
and planted errors (Spark and Glimmer from the cache only), so the counts match
results/readback-eval.md. Only aggregate numbers are written (results/readback-labels.md).
"""

from __future__ import annotations

import argparse
import csv
import random
import sys
from collections import Counter
from datetime import UTC, datetime
from pathlib import Path

from readback import rules
from readback.compare import compare
from readback.datasets import DATASETS, load_transcripts
from readback.glimmer import GlimmerParser
from readback.llm import SparkParser
from readback.metrics import discover_designators
from readback.pairs import inject_error, mine_pairs

ROOT = Path(__file__).resolve().parent.parent
RAW = ROOT / "results" / "raw"
LABELS = ("REAL", "AMBIG", "ABBREV", "CLIP", "PARSE", "PAIR", "CORPUS")
CAUSES = {
    "ABBREV": "callsign shortened or left out",
    "CLIP": "transcript clipped",
    "PARSE": "parser mistake",
    "PAIR": "mispaired exchange",
    "CORPUS": "transcription error",
}


class CacheOnly:
    """Stands in for the Spark chat client and the Glimmer remote: refuses any live call."""

    model = "muse-spark-1.3"

    def structured(self, *_args, **_kwargs):
        raise RuntimeError("Spark answer not in the cache")

    def remote(self, todo):
        raise RuntimeError(f"{len(todo)} Glimmer answers not in the cache")


def flagged(instruction, readback) -> bool:
    return any(f.severity == "error" for f in compare(instruction, readback))


def load_labels(path: Path) -> dict[tuple[str, str], str]:
    with path.open(encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f))
    bad = [r["id"] for r in rows if r["label"] not in LABELS]
    if bad:
        sys.exit(f"unknown labels in {path}: {bad}")
    return {(r["instruction"], r["readback"]): r["label"] for r in rows}


def precision_range(caught: int, subset_labels: Counter) -> tuple[float, float]:
    """(strict, lenient) precision on the planted subset with the labels applied."""
    flags = sum(subset_labels.values())
    strict_tp = caught + subset_labels["REAL"]
    lenient_tp = caught + subset_labels["REAL"] + subset_labels["AMBIG"]
    lenient_all = flags - subset_labels["ABBREV"] + caught
    return strict_tp / max(caught + flags, 1), lenient_tp / max(lenient_all, 1)


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawTextHelpFormatter)
    ap.add_argument("--tagger", type=Path, default=ROOT / "models" / "tagger.pt")
    ap.add_argument("--labels", type=Path, default=RAW / "flagged-labels.csv")
    ap.add_argument("--seed", type=int, default=7)
    ap.add_argument("--out", type=Path, default=ROOT / "results" / "readback-labels.md")
    args = ap.parse_args()

    labels = load_labels(args.labels)
    transcripts = {
        name: load_transcripts(ROOT / "data" / "raw" / filename, name)
        for name, (_, filename) in DATASETS.items()
    }
    designators = discover_designators(t.text for ts in transcripts.values() for t in ts)

    def rule_parse(text: str):
        return rules.parse(text, designators)

    pairs = mine_pairs(transcripts["uwb-atcc"], rule_parse)
    planted = []
    for p in pairs:
        rng = random.Random(f"{args.seed}:{p.instruction.id}")
        if (res := inject_error(p.instruction.text, p.readback.text, designators, rng)) is not None:
            planted.append((p, res[0]))

    from readback.tagger.model import Tagger

    tagger = Tagger.load(args.tagger)
    spark = SparkParser(CacheOnly(), RAW / "llm-cache")
    glimmer = GlimmerParser(RAW / "llm-cache", remote=CacheOnly())
    parsers = {
        "rules": rule_parse,
        f"tagger (round {tagger.meta.get('round', '?')})": tagger.parse,
        "Muse Spark": spark,
        "Glimmer 30B, fine-tuned": None,
    }
    texts = sorted({p.instruction.text for p in pairs} | {p.readback.text for p in pairs}
                   | {text for _, text in planted})  # fmt: skip
    glimmer_parsed = dict(zip(texts, glimmer.many(texts), strict=True))

    real_pairs = {(p.instruction.text, p.readback.text) for p in pairs}
    unlabeled: set[tuple[str, str]] = set()
    rows = []
    for name, parse in parsers.items():
        parsed = glimmer_parsed if parse is None else {t: parse(t) for t in texts}
        real = Counter()
        for p in pairs:
            key = (p.instruction.text, p.readback.text)
            if flagged(parsed[key[0]], parsed[key[1]]):
                if key not in labels:
                    unlabeled.add(key)
                real[labels.get(key, "REAL")] += 1
        caught, subset = 0, Counter()
        for p, text in planted:
            caught += flagged(parsed[p.instruction.text], parsed[text])
            key = (p.instruction.text, p.readback.text)
            if flagged(parsed[key[0]], parsed[key[1]]):
                subset[labels.get(key, "REAL")] += 1
        rows.append((name, real, caught, subset))
        flags = sum(real.values())
        print(f"{name}: {flags} real flags {dict(real)}, caught {caught}/{len(planted)}")
    if unlabeled:
        sys.exit(f"{len(unlabeled)} flagged pairs have no label; add them to {args.labels}")

    n_real = sum(1 for key, lab in labels.items() if lab == "REAL" and key in real_pairs)
    lines = [
        "# Readback checking: flagged real pairs, hand-labeled",
        "",
        f"Generated {datetime.now(UTC):%Y-%m-%d %H:%M} UTC by `scripts/flagged_precision.py`. "
        f"Same {len(pairs)} real pairs",
        f"and {len(planted)} planted errors as [`readback-eval.md`](readback-eval.md) (seed "
        f"{args.seed}). Every real pair any parser",
        f"flagged ({len(labels)} in all) was read and labeled; {n_real} hold a genuine readback "
        "error in the transcript.",
        "",
        "## What the flags on real pairs were",
        "",
        "| Parser | Flagged | Real error | Unclear | "
        + " | ".join(CAUSES.values())
        + " | False alarms per 100 pairs |",
        "|---|---|---|---|" + "---|" * len(CAUSES) + "---|",
    ]
    for name, real, _, _ in rows:
        false = sum(real[c] for c in CAUSES)
        lines.append(
            f"| {name} | {sum(real.values())} | {real['REAL']} | {real['AMBIG']} | "
            + " | ".join(str(real[c]) for c in CAUSES)
            + f" | {100 * false / len(pairs):.1f} |"
        )
    lines += [
        "",
        "## Precision with the labels applied",
        "",
        "| Parser | Recall | Precision before (approx.) | Precision, strict | "
        "Precision, lenient | Genuine errors flagged |",
        "|---|---|---|---|---|---|",
    ]
    for name, real, caught, subset in rows:
        before = caught / max(caught + sum(subset.values()), 1)
        strict, lenient = precision_range(caught, subset)
        lines.append(
            f"| {name} | {100 * caught / len(planted):.1f}% | {100 * before:.1f}% | "
            f"{100 * strict:.1f}% | {100 * lenient:.1f}% | {real['REAL']} of {n_real} |"
        )
    lines += [
        "",
        "- *Strict*: shortened callsigns and unclear pairs count as false alarms. *Lenient*:",
        "  shortened callsigns are left out (pilots often shorten them; ICAO asks for the full",
        "  callsign) and unclear pairs count as genuine.",
        "- Clipped transcripts come from how the corpus cuts transmissions. A live monitor",
        "  hears whole transmissions, so those false alarms say more about the corpus than the",
        "  parsers. Parser mistakes are the ones to fix.",
        "- One labeler, from transcripts only; unclear pairs need the audio.",
    ]
    args.out.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"wrote {args.out.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
