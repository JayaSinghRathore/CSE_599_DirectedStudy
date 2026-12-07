"""Shared simulator paths and ring timing utilities."""

from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUTPUT_KEYS = {
    "FLOW_INPUT_FILE", "FCT_OUTPUT_FILE", "CNP_OUTPUT_FILE", "PFC_OUTPUT_FILE",
    "VOQ_MON_FILE", "VOQ_MON_DETAIL_FILE", "UPLINK_MON_FILE", "CONN_MON_FILE",
}


def active_intervals(intervals):
    """Merge transfer intervals to count each nanosecond of step activity once."""
    merged = []
    for start, end in sorted(intervals):
        if merged and start <= merged[-1][1]:
            merged[-1] = merged[-1][0], max(merged[-1][1], end)
        else:
            merged.append((start, end))
    return merged
