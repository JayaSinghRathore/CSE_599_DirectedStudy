"""Straggler analysis for Profile F runs (CSE 599).

In a ring all-reduce every rank waits for its predecessor before it can
start the next step, so one slow transfer can hold up the whole ring.
When one spine link is slower, the transfers that send their bytes over
that link are the ones I expect to finish last.

For one run this script looks at every ring step (7 reduce-scatter + 7
all-gather = 14 steps, 8 transfers each) and finds:

  - the straggler: the transfer that finished last in that step
  - the straggler gap: last finish time minus the median finish time,
    i.e. how long the step was held up by its slowest transfer
  - how much of each transfer's bytes went over the slow spine

Inputs are files the runner already writes in every run folder:
  transfers.csv   one row per transfer (rank, step, phase, start, completion)
  flow_paths.csv  bytes each flow sent through each (ToR, spine) uplink

Usage:
  python3 -m analysis.straggler_analysis RUN_FOLDER [--slow-spine 15]
"""

import argparse
import csv
import statistics
from collections import defaultdict
from pathlib import Path


def read_csv(path):
    with open(path) as f:
        return list(csv.DictReader(f))


def slow_share_per_flow(flow_paths_file, slow_spine):
    """Fraction of each flow's uplink bytes that went through the slow spine."""
    total = defaultdict(int)
    slow = defaultdict(int)
    for row in read_csv(flow_paths_file):
        flow = int(row["flow_id"])
        b = int(row["wire_bytes"])
        total[flow] += b
        if int(row["spine"]) == slow_spine:
            slow[flow] += b
    share = {}
    for flow in total:
        share[flow] = slow[flow] / total[flow] if total[flow] > 0 else 0.0
    return share


def analyze_run(folder, slow_spine=15):
    folder = Path(folder)
    transfers = read_csv(folder / "transfers.csv")
    share = slow_share_per_flow(folder / "flow_paths.csv", slow_spine)

    # group the 112 transfers into the 14 ring steps
    steps = defaultdict(list)
    for t in transfers:
        step = int(t["step"])
        if t["phase"] == "all-gather":
            step += 7
        steps[step].append(t)

    gaps = []
    straggler_shares = []
    other_shares = []
    slow_straggler_steps = 0
    for step in sorted(steps):
        group = steps[step]
        finish = [int(t["completion_ns"]) for t in group]
        last = max(group, key=lambda t: int(t["completion_ns"]))
        gaps.append(max(finish) - statistics.median(finish))

        s = share.get(int(last["flow_id"]), 0.0)
        straggler_shares.append(s)
        if s > 0.5:
            slow_straggler_steps += 1
        for t in group:
            if t is not last:
                other_shares.append(share.get(int(t["flow_id"]), 0.0))

    all_shares = [share.get(int(t["flow_id"]), 0.0) for t in transfers]
    return {
        "steps": len(steps),
        "straggler_gap_ms": sum(gaps) / 1e6,          # total time lost to stragglers
        "mean_step_gap_us": statistics.mean(gaps) / 1e3,
        "slow_straggler_steps": slow_straggler_steps,  # steps whose straggler was mostly on the slow spine
        "straggler_slow_share": statistics.mean(straggler_shares),
        "other_slow_share": statistics.mean(other_shares),
        "transfer_slow_share": statistics.mean(all_shares),
    }


def main():
    parser = argparse.ArgumentParser(description="Straggler analysis for one Profile F run")
    parser.add_argument("run_folder", type=Path)
    parser.add_argument("--slow-spine", type=int, default=15)
    args = parser.parse_args()
    result = analyze_run(args.run_folder, args.slow_spine)
    for key, value in result.items():
        if isinstance(value, float):
            print(f"{key:22} {value:.3f}")
        else:
            print(f"{key:22} {value}")


if __name__ == "__main__":
    main()
