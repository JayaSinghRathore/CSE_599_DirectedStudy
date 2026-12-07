"""Shared log and output helpers for the historical Symphony experiments."""

import csv
from collections import Counter

from analysis.common.study_common import active_intervals


def write_csv(path, fields, rows):
    with path.open("w", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=fields)
        writer.writeheader()
        writer.writerows(rows)


def overlap_timeline(operations, ranks, origin, step_count=None):
    # Take the union within each step before counting simultaneous steps.
    change = Counter()
    step_ends = []
    for step in range(2 * (ranks - 1) if step_count is None else step_count):
        intervals = sorted(operations[step, rank] for rank in range(ranks))
        for start, end in active_intervals(intervals):
            change[start - origin] += 1
            change[end - origin] -= 1
        step_ends.append(max(end for _, end in intervals) - origin)
    count, timeline = 0, []
    for time, delta in sorted(change.items()):
        count += delta
        if not timeline or timeline[-1][1] != count:
            timeline.append((time, count))
    assert count == 0
    return timeline, step_ends


def fields(line):
    return dict(item.split("=", 1) for item in line.split()[1:])
