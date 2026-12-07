"""Recheck the committed 512 KiB Profile F results (tasks B1-B3).

B1: every (scenario, seed, treatment) appears once, with a positive CCT.
B2: paired improvements recomputed from run-summary.csv match paired-cct.csv.
B3: medians and win/loss counts match paired-cct-summary.csv; the bootstrap
    intervals are recomputed and the largest difference is reported.

Run from the repository root:  python3 -m analysis.check_profile_f_512k
"""

import csv
import random
import statistics
from collections import Counter
from pathlib import Path

RESULTS = Path(__file__).resolve().parents[1] / "results" / "profile-f"


def rows(name):
    with (RESULTS / name).open() as stream:
        return list(csv.DictReader(stream))


def main():
    runs = rows("run-summary.csv")
    keys = Counter((r["scenario"], r["seed"], r["treatment"]) for r in runs)
    scenarios = sorted({k[0] for k in keys})
    seeds = sorted({k[1] for k in keys}, key=int)
    treatments = sorted({k[2] for k in keys})
    expected = {(s, d, t) for s in scenarios for d in seeds for t in treatments}
    print(f"B1  runs: {len(runs)}  expected: {len(expected)}  "
          f"missing: {len(expected - set(keys))}  duplicates: {sum(c > 1 for c in keys.values())}")
    print(f"    chunk sizes: {sorted({r['chunk'] for r in runs})}  "
          f"invalid CCT: {sum(float(r['cct_ns'] or 0) <= 0 for r in runs)}")
    gaps = [r for r in runs if float(r["receiver_ooo_notifications"] or 0) > 0]
    flushes = [r for r in runs if float(r["voq_timer_flushes"] or 0) > 0]
    print(f"    runs with gap NACKs: {len(gaps)} "
          f"({sum(float(r['receiver_ooo_notifications']) for r in gaps):.0f} total); "
          f"runs with VOQ timer flushes: {len(flushes)} "
          f"({sum(float(r['voq_timer_flushes']) for r in flushes):.0f} total)")

    cct = {(r["scenario"], r["seed"], r["treatment"]): float(r["cct_ns"]) for r in runs}
    pairs = rows("paired-cct.csv")
    worst = 0.0
    for p in pairs:
        ref = cct[p["scenario"], p["seed"], p["baseline"]]
        var = cct[p["scenario"], p["seed"], p["variant"]]
        worst = max(worst, abs(100 * (ref - var) / ref - float(p["improvement_pct"])))
    print(f"B2  paired comparisons: {len(pairs)}  "
          f"largest difference from paired-cct.csv: {worst:.2e} percentage points")

    rng = random.Random(589)
    groups = rows("paired-cct-summary.csv")
    median_diff = interval_diff = 0.0
    count_mismatch = 0
    for g in groups:
        values = [float(p["improvement_pct"]) for p in pairs
                  if (p["scenario"], p["variant"], p["baseline"]) ==
                  (g["scenario"], g["variant"], g["baseline"])]
        median_diff = max(median_diff, abs(statistics.median(values) - float(g["median"])))
        wins, losses = sum(v > 0 for v in values), sum(v < 0 for v in values)
        count_mismatch += (wins, losses) != (int(g["wins"]), int(g["losses"]))
        boot = sorted(statistics.median(rng.choices(values, k=len(values))) for _ in range(20000))
        low, high = boot[499], boot[19499]
        interval_diff = max(interval_diff, abs(low - float(g["median_ci95_low"])),
                            abs(high - float(g["median_ci95_high"])))
    print(f"B3  groups: {len(groups)}  largest median difference: {median_diff:.2e}  "
          f"win/loss mismatches: {count_mismatch}")
    print(f"    largest bootstrap-bound difference: {interval_diff:.2f} percentage points "
          "(resampling noise is expected)")
    sep = [p for p in pairs if p["variant"] == "conweave-symphony-separated"
           and p["baseline"] == "conweave-symphony"]
    print(f"    separated beats shared CE in {sum(float(p['improvement_pct']) > 0 for p in sep)} "
          f"of {len(sep)} pairs")


if __name__ == "__main__":
    main()
