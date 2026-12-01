"""Confidence intervals and paired tests for the parser scores in results/parser-eval.md.

    python scripts/ci_gold.py --tagger path/to/tagger.pt

Re-scores the same four parsers on the same hand-labeled sets as `eval_gold.py`, using only
the cached Spark and Glimmer answers (no API or Modal calls: a cache miss is an error), then
adds:

- 95% bootstrap intervals (percentile, transmissions resampled with replacement) for exact
  match, item F1 (micro, recomputed per resample) and callsign accuracy;
- paired bootstrap intervals for the difference between each pair of parsers;
- exact McNemar tests (two-sided binomial on the discordant transmissions) for exact match
  and callsign accuracy.

Only aggregate numbers are written (results/parser-ci.md), as for the other evaluations.
"""

from __future__ import annotations

import argparse
import sys
from datetime import UTC, datetime
from itertools import combinations
from pathlib import Path

import numpy as np
from scipy.stats import binomtest

from readback import rules
from readback.datasets import load_transcripts
from readback.metrics import discover_designators
from readback.tagger.decode import tidy
from readback.tagger.evaluate import _items, same
from readback.tagger.gold import BLIND_CORPUS, CORPUS, load_blind, load_gold

ROOT = Path(__file__).resolve().parent.parent
CACHE = ROOT / "results" / "raw" / "llm-cache"
SETS = {
    "blind": "ATCO2 set 2, blind",
    "gold_test": "Prague (UWB-ATCC), held-out half",
}
METRICS = ("exact", "item_f1", "callsign")


class CacheOnly:
    """Stands in for the Spark chat client and the Glimmer remote: refuses any live call."""

    model = "muse-spark-1.3"

    def structured(self, *_args, **_kwargs):
        raise RuntimeError("Spark answer not in the cache")

    def remote(self, todo):
        raise RuntimeError(f"{len(todo)} Glimmer answers not in the cache")


def per_example(preds, golds) -> dict[str, np.ndarray]:
    """Per-transmission exact, callsign and item true/false positives and false negatives."""
    rows = {k: [] for k in ("exact", "callsign", "tp", "fp", "fn")}
    for p, g in zip(preds, golds, strict=True):
        pi, gi = _items(p), _items(g)
        rows["exact"].append(same(p, g))
        rows["callsign"].append(p.callsign == g.callsign)
        rows["tp"].append(sum((pi & gi).values()))
        rows["fp"].append(sum((pi - gi).values()))
        rows["fn"].append(sum((gi - pi).values()))
    return {k: np.asarray(v, dtype=float) for k, v in rows.items()}


def metrics(ex: dict[str, np.ndarray], idx: np.ndarray) -> np.ndarray:
    """Exact, item F1 and callsign for the resamples in idx (shape: resamples x n)."""
    tp, fp, fn = (ex[k][idx].sum(axis=-1) for k in ("tp", "fp", "fn"))
    p = np.divide(tp, tp + fp, out=np.ones_like(tp), where=(tp + fp) > 0)
    r = np.divide(tp, tp + fn, out=np.ones_like(tp), where=(tp + fn) > 0)
    f1 = np.divide(2 * p * r, p + r, out=np.zeros_like(p), where=(p + r) > 0)
    return np.stack([ex["exact"][idx].mean(axis=-1), f1, ex["callsign"][idx].mean(axis=-1)])


def ci(samples: np.ndarray) -> tuple[float, float]:
    lo, hi = np.percentile(samples, [2.5, 97.5])
    return float(lo), float(hi)


def mcnemar(a: np.ndarray, b: np.ndarray) -> tuple[int, int, float]:
    """Discordant counts (a right only, b right only) and the exact two-sided p-value."""
    only_a = int(((a == 1) & (b == 0)).sum())
    only_b = int(((a == 0) & (b == 1)).sum())
    n = only_a + only_b
    p = binomtest(only_a, n, 0.5).pvalue if n else 1.0
    return only_a, only_b, float(p)


def build_parsers(tagger_path: Path):
    from readback.glimmer import GlimmerParser
    from readback.llm import SparkParser
    from readback.tagger.model import Tagger

    uwb = discover_designators(t.text for t in load_transcripts(CORPUS, "uwb-atcc"))
    atco2 = discover_designators(t.text for t in load_transcripts(BLIND_CORPUS, "atco2-1h"))
    tagger = Tagger.load(tagger_path)
    spark = SparkParser(CacheOnly(), CACHE)
    glimmer = GlimmerParser(CACHE, remote=CacheOnly())
    return {
        "rule-based": lambda gs: [
            rules.parse(g.text, atco2 if g.id.startswith("atco2") else uwb) for g in gs
        ],
        f"tagger (round {tagger.meta.get('round', '?')})": lambda gs: [
            tagger.parse(g.text) for g in gs
        ],
        "Muse Spark": lambda gs: [spark(g.text) for g in gs],
        "Glimmer 30B, fine-tuned": lambda gs: glimmer.many([g.text for g in gs]),
    }


def evaluate(examples, parsers, rng, resamples):
    """Point scores, bootstrap intervals and paired comparisons for one test set."""
    golds = [g.clearance for g in examples]
    n = len(golds)
    idx = rng.integers(0, n, size=(resamples, n))
    full = np.arange(n)[None, :]
    per, boot, point = {}, {}, {}
    for name, parse in parsers.items():
        per[name] = per_example([tidy(p) for p in parse(examples)], golds)
        point[name] = metrics(per[name], full)[:, 0]
        boot[name] = metrics(per[name], idx)
    pairs = []
    for a, b in combinations(parsers, 2):
        diff = boot[a] - boot[b]
        tests = [mcnemar(per[a][m], per[b][m]) for m in ("exact", "callsign")]
        pairs.append((a, b, point[a] - point[b], [ci(d) for d in diff], tests))
    return n, point, boot, pairs


def report(results, resamples, seed, tagger_name) -> list[str]:
    pct = lambda x: f"{100 * x:.1f}"  # noqa: E731
    lines = [
        "# Parser scores with confidence intervals",
        "",
        f"Generated {datetime.now(UTC):%Y-%m-%d %H:%M} UTC by `scripts/ci_gold.py`, "
        f"{resamples:,} bootstrap resamples, seed {seed}. Same sets, parsers and scoring as",
        "[`parser-eval.md`](parser-eval.md); Spark and Glimmer answers come from the cache that",
        f"run wrote, and the tagger is {tagger_name}. Intervals are 95% percentile bootstrap",
        "over transmissions; item F1 is recomputed (micro) in every resample.",
        "",
    ]
    for key, (n, point, boot, pairs) in results.items():
        lines += [f"## {SETS[key]} (n = {n})", "",
                  "| Parser | Exact [95% CI] | Item F1 [95% CI] | Callsign [95% CI] |",
                  "|---|---|---|---|"]  # fmt: skip
        for name in point:
            cells = [
                f"{pct(point[name][i])} [{pct(ci(boot[name][i])[0])}, {pct(ci(boot[name][i])[1])}]"
                for i in range(len(METRICS))
            ]
            lines.append(f"| {name} | " + " | ".join(cells) + " |")
        lines += ["", "Paired differences (row parser minus column parser), 95% paired bootstrap",
                  "interval, and exact McNemar p for exact match and callsign (discordant counts",
                  "in brackets: first parser right only / second right only).", "",
                  "| A vs B | Δ exact [CI] | Δ item F1 [CI] | Δ callsign [CI] "
                  "| McNemar exact | McNemar callsign |",
                  "|---|---|---|---|---|---|"]  # fmt: skip
        for a, b, delta, cis, tests in pairs:
            sgn = lambda x: f"{100 * x:+.1f}"  # noqa: E731
            pairs_ci = zip(delta, cis, strict=True)
            cells = [f"{sgn(d)} [{sgn(lo)}, {sgn(hi)}]" for d, (lo, hi) in pairs_ci]
            tcells = [f"p = {p:.3g} ({x}/{y})" for x, y, p in tests]
            lines.append(f"| {a} vs {b} | " + " | ".join(cells + tcells) + " |")
        lines.append("")
    lines += [
        "A difference whose interval contains 0, or whose McNemar p is above 0.05, is not",
        "established on this set. Six pairs are compared per set, so for a family-wise 5% level",
        "use p < 0.05 / 6 ≈ 0.0083 (Bonferroni).",
    ]
    return lines


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawTextHelpFormatter)
    ap.add_argument("--tagger", type=Path, default=ROOT / "models" / "tagger.pt",
                    help="tagger checkpoint (the published table used round 248)")  # fmt: skip
    ap.add_argument("--resamples", type=int, default=10_000)
    ap.add_argument("--seed", type=int, default=2026)
    ap.add_argument("--out", type=Path, default=ROOT / "results" / "parser-ci.md")
    args = ap.parse_args()

    gold = load_gold()
    sets = {"blind": load_blind(), "gold_test": [g for g in gold if g.split == "test"]}
    if not all(sets.values()):
        sys.exit("labeled sets missing on this machine; run scripts/fetch_data.py first")

    parsers = build_parsers(args.tagger)
    tagger_name = next(k for k in parsers if k.startswith("tagger"))
    rng = np.random.default_rng(args.seed)
    results = {k: evaluate(v, parsers, rng, args.resamples) for k, v in sets.items()}
    for key, (_, point, _, _) in results.items():
        for name, p in point.items():
            print(f"{key:9} {name:26} exact {p[0]:.3f}  item F1 {p[1]:.3f}  callsign {p[2]:.3f}")

    args.out.write_text("\n".join(report(results, args.resamples, args.seed, tagger_name)) + "\n",
                        encoding="utf-8")  # fmt: skip
    print(f"wrote {args.out.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
