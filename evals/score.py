#!/usr/bin/env python3
"""Report calibrated scores and paired outcomes from a manually scored blind batch."""
import argparse
import csv
import json
from pathlib import Path
from statistics import mean
import sys

WEIGHTS = {"accuracy": 30, "insight": 25, "voice": 20, "usefulness": 15, "readability": 10}
VARIANTS = ("baseline", "v1", "v2")
CASES = {c["id"]: c["category"] for c in json.loads((Path(__file__).parent / "cases.json").read_text(encoding="utf-8"))}


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("csv", type=Path, help="one unblinded batch, one score per case and variant")
    args = ap.parse_args()
    scores = {}
    try:
        with args.csv.open(encoding="utf-8-sig", newline="") as handle:
            for row in csv.DictReader(handle):
                case, variant = row["case_id"], row["variant"]
                if case not in CASES or variant not in VARIANTS:
                    raise ValueError(f"unknown case/variant: {case}/{variant}")
                if (case, variant) in scores:
                    raise ValueError(f"duplicate score: {case}/{variant}")
                values = {key: float(row[key]) for key in WEIGHTS}
                if not all(0 <= value <= 5 for value in values.values()):
                    raise ValueError(f"score outside 0..5: {case}/{variant}")
                if row["fatal"] not in {"0", "1"}:
                    raise ValueError(f"fatal must be 0 or 1: {case}/{variant}")
                fatal = row["fatal"] == "1"
                score = 0 if fatal else sum(values[key] * weight / 5 for key, weight in WEIGHTS.items())
                scores[case, variant] = score, fatal
    except (OSError, KeyError, TypeError, ValueError) as e:
        print(f"invalid scores: {e}", file=sys.stderr)
        return 2

    print(f"coverage: {len(scores)}/{len(CASES)*len(VARIANTS)} (incomplete arms are not comparable as complete runs)")
    for variant in VARIANTS:
        rows = [(case, score, fatal) for (case, name), (score, fatal) in scores.items() if name == variant]
        if not rows:
            print(f"{variant}: no results")
            continue
        print(f"{variant}: {len(rows)}/{len(CASES)} cases; mean {mean(s for _, s, _ in rows):.1f}; fatal failures {sum(f for _, _, f in rows)}")
        for category in sorted(set(CASES.values())):
            group = [s for case, s, _ in rows if CASES[case] == category]
            print(f"  {category}: {len(group)} scored" + (f", mean {mean(group):.1f}" if group else ""))
    for other in ("baseline", "v1"):
        paired = [(scores[c, "v2"][0], scores[c, other][0]) for c in CASES
                  if (c, "v2") in scores and (c, other) in scores]
        if paired:
            delta = mean(a - b for a, b in paired)
            print(f"v2 vs {other}: {len(paired)} paired cases; delta {delta:+.1f}; wins/ties/losses "
                  f"{sum(a>b for a,b in paired)}/{sum(a==b for a,b in paired)}/{sum(a<b for a,b in paired)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
