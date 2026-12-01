"""Run-to-run variance of Muse Spark as a clearance parser on the blind ATCO2 set.

    python scripts/spark_variance.py --runs 5        # needs MODEL_API_KEY

Each run parses every blind transmission again with the cache off, at the API's default
sampling settings, as the monitor does. Answers are kept per run in results/raw/spark-variance/
(gitignored; a finished run is reused, so an interrupted job resumes). Only aggregate numbers
are written to results/spark-variance.md: mean, standard deviation and range of each score
across runs, the original cached run for reference, and how often the runs agree.
"""

from __future__ import annotations

import argparse
import json
import sys
from concurrent.futures import ThreadPoolExecutor
from datetime import UTC, datetime
from pathlib import Path

import numpy as np
from dotenv import load_dotenv

from readback.clearance import Clearance
from readback.llm import MuseChat, SparkParser
from readback.tagger.decode import tidy
from readback.tagger.evaluate import same, score
from readback.tagger.gold import load_blind

ROOT = Path(__file__).resolve().parent.parent
RAW = ROOT / "results" / "raw" / "spark-variance"
CACHE = ROOT / "results" / "raw" / "llm-cache"


def run_once(path: Path, texts: list[str], parser: SparkParser, workers: int) -> list[Clearance]:
    """Parse every text once, or reuse a finished run saved at path."""
    if path.exists():
        rows = [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines()]
        if len(rows) == len(texts):
            return [Clearance.from_dict(r) for r in rows]
    with ThreadPoolExecutor(max_workers=workers) as pool:
        preds = list(pool.map(parser, texts))
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text("\n".join(json.dumps(p.to_dict()) for p in preds) + "\n", encoding="utf-8")
    return preds


def summary(values: list[float]) -> str:
    v = 100 * np.asarray(values)
    return f"{v.mean():.1f} ± {v.std(ddof=1):.1f} ({v.min():.1f}–{v.max():.1f})"


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawTextHelpFormatter)
    ap.add_argument("--runs", type=int, default=5)
    ap.add_argument("--concurrency", type=int, default=8)
    ap.add_argument("--out", type=Path, default=ROOT / "results" / "spark-variance.md")
    args = ap.parse_args()
    load_dotenv(ROOT / ".env")

    blind = load_blind()
    if not blind:
        sys.exit("blind set missing on this machine; run scripts/fetch_data.py first")
    texts, golds = [g.text for g in blind], [g.clearance for g in blind]
    chat = MuseChat()
    live = SparkParser(chat, None)

    runs = []
    for i in range(1, args.runs + 1):
        preds = [tidy(p) for p in run_once(RAW / f"run{i}.jsonl", texts, live, args.concurrency)]
        m = score(preds, golds)
        runs.append((preds, m))
        print(f"run {i}: exact {m['exact']:.3f}  item F1 {m['item_f1']:.3f}  "
              f"callsign {m['callsign']:.3f}", flush=True)  # fmt: skip

    cached = score([tidy(SparkParser(chat, CACHE)(t)) for t in texts], golds)
    right = np.array([[same(p, g) for p, g in zip(preds, golds, strict=True)] for preds, _ in runs])
    first = runs[0][0]
    agree = np.mean([all(same(preds[j], first[j]) for preds, _ in runs) for j in range(len(texts))])
    always, never = right.all(axis=0).mean(), (~right.any(axis=0)).mean()

    lines = [
        "# Muse Spark run-to-run variance on the blind ATCO2 set",
        "",
        f"Generated {datetime.now(UTC):%Y-%m-%d %H:%M} UTC by `scripts/spark_variance.py`: "
        f"{args.runs} uncached runs of {chat.model}",
        f"on the {len(texts)} blind transmissions, default sampling, reference transcripts, same",
        "`tidy` and scoring as [`parser-eval.md`](parser-eval.md).",
        "",
        "| | Exact | Item F1 | Callsign |",
        "|---|---|---|---|",
    ]
    for i, (_, m) in enumerate(runs, 1):
        lines.append(f"| run {i} | {100 * m['exact']:.1f} | {100 * m['item_f1']:.1f} | "
                     f"{100 * m['callsign']:.1f} |")  # fmt: skip
    lines += [
        "| **mean ± SD (range)** | "
        + " | ".join(summary([m[k] for _, m in runs]) for k in ("exact", "item_f1", "callsign"))
        + " |",
        f"| published run (cache) | {100 * cached['exact']:.1f} | {100 * cached['item_f1']:.1f} | "
        f"{100 * cached['callsign']:.1f} |",
        "",
        f"- All {args.runs} runs give the identical clearance for {100 * agree:.1f}% of "
        "transmissions.",
        f"- Exactly right in every run: {100 * always:.1f}%; in no run: {100 * never:.1f}%; "
        f"in some runs only: {100 * (1 - always - never):.1f}%.",
    ]
    args.out.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"wrote {args.out.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
