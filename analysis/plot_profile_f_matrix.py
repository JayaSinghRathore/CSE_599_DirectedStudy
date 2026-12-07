#!/usr/bin/env python3
"""Plot the complete four-size, nine-treatment Profile F sweep."""

import argparse
from collections import defaultdict
import concurrent.futures
import csv
import multiprocessing
from pathlib import Path
from statistics import median

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages
import numpy as np

from analysis.common.paired_metrics import cct_improvement, median_bootstrap_interval
from analysis.common.profile_f_metrics import read_csv, records, recoveries, write_csv
from analysis.run_profile_f import MATRIX_TREATMENTS, SCENARIOS


CHUNKS = (524288, 1048576, 2097152, 4194304)
SIZE_LABELS = ("512 KiB", "1 MiB", "2 MiB", "4 MiB")
SEEDS = tuple(range(1, 11))
MODES = tuple(MATRIX_TREATMENTS)
LABELS = ("ECMP + DCQCN", "ECMP + Symphony", "ConWeave",
          "Original · shared", "Original · separated",
          "Egress · shared", "Egress · separated",
          "Local alpha · shared", "Local alpha · separated")
STYLES = ("-", "-", "-", "-", "--", "-", "--", "-", "--")
COLORS = ("#777777", "#955196", "#000000", "#b85a0e", "#b85a0e",
          "#3a923a", "#3a923a", "#0073a8", "#0073a8")
CW, ES, ED, LS, LD = (MODES[i] for i in (2, 5, 6, 7, 8))
CONTRASTS = ((LS, ES), (LD, ED), (LS, CW), (LD, CW), (LD, LS))
METRICS = {
    "mean_steps": "Mean active logical steps",
    "peak_tor_alpha": "Peak ToR alpha",
    "symphony_marks": "Symphony marks",
    "queue_marks": "Queue ECN marks",
    "collective_rate_cuts": "Collective sender rate cuts",
    "sender_pacing_gbps": "Sender pacing (Gb/s)",
    "fabric_data_util_pct": "Fabric collective-data utilization (%)",
    "notify": "ConWeave NOTIFYs",
    "forwarded_reroutes": "Forwarded reroutes",
    "median_last_cnp_to_ack_ms": "Median last CNP to ACK (ms)",
    "voq_packets": "Packets buffered in VOQs",
    "receiver_ooo_notifications": "Receiver sequence-gap notifications",
}


def csv_rows(path):
    with path.open() as stream:
        return list(csv.DictReader(stream))


def collect(folder, summary, status):
    start = int(summary["start_ns"])
    cct = int(summary["cct_ns"])
    end = start + cct
    transfers = read_csv(folder / "transfers.csv")
    transfer_ends = {r["flow_id"]: r["completion_ns"] for r in transfers}
    if len(transfer_ends) != 112 or max(transfer_ends.values()) != end:
        raise ValueError(f"unexpected transfer completions in {folder}")
    rows = csv_rows(folder / "rates.csv")
    pacing = sum(int(r["rate_sum"]) for r in rows) / sum(int(r["packets"]) for r in rows)
    fabric_bytes = sum(int(r["collective_bytes"]) for r in csv_rows(folder / "ports.csv")
                       if int(r["node"]) in (12, 13) and int(r["peer"]) in (14, 15))
    events = defaultdict(list)
    tor_alpha = None
    prefixes = {"SYMPHONY_WINDOW", "SYMPHONY_CNP", "SYMPHONY_RATE"}
    for kind, row in records(folder / "collective.log", prefixes):
        if kind == "SYMPHONY_WINDOW":
            if row["switch"] in (12, 13):
                tor_alpha = max(tor_alpha or 1, row["alpha_after"])
        else:
            events[kind].append(row)
    recovery = recoveries(events, transfers)
    cuts = sum(row["rate_cuts"] for row in recovery)
    tails = [row["post_cnp_ns"] / 1e6 for row in recovery if row["post_cnp_ns"] is not None]
    values = {k: float(summary[k]) for k in
              ("mean_steps", "peak_steps", "symphony_marks", "queue_marks", "both_marks", "notify",
               "forwarded_reroutes", "voq_packets", "receiver_ooo_notifications", "reply_timeouts")}
    return dict(chunk=int(summary["chunk"]), seed=int(summary["seed"]),
                scenario=summary["scenario"], treatment=summary["treatment"],
                cct_ms=cct / 1e6, peak_tor_alpha=tor_alpha, collective_rate_cuts=cuts,
                sender_pacing_gbps=pacing / 1e9,
                fabric_data_util_pct=fabric_bytes * 800 / (40 * cct),
                median_last_cnp_to_ack_ms=median(tails) if tails else None,
                wall_seconds=float(status["wall_seconds"]),
                timeout_seconds=int(status["timeout_seconds"]), **values)


def collect_matrix(root, workers):
    jobs = []
    configurations = {(scenario, mode) for scenario in SCENARIOS for mode in MODES}
    for chunk in CHUNKS:
        for seed in SEEDS:
            batch = root / f"bytes-{chunk}" / f"seed-{seed}"
            status_rows = csv_rows(batch / "run-status.csv")
            summary_rows = csv_rows(batch / "summary.csv")
            status = {(r["scenario"], r["treatment"]): r for r in status_rows}
            summaries = {(r["scenario"], r["treatment"]): r for r in summary_rows}
            if (len(status_rows) != len(configurations) or
                len(summary_rows) != len(configurations) or
                status.keys() != configurations or summaries.keys() != configurations or
                any(r["status"] != "completed" for r in status.values()) or
                any((int(r["seed"]), int(r["chunk"])) != (seed, chunk)
                    for r in status_rows + summary_rows)):
                raise ValueError(f"incomplete or unmatched matrix in {batch}")
            jobs.extend((batch / scenario / mode, summaries[scenario, mode], status[scenario, mode])
                        for scenario in SCENARIOS for mode in MODES)
    with concurrent.futures.ProcessPoolExecutor(max_workers=workers, mp_context=multiprocessing.get_context("spawn")) as pool:
        tasks = [pool.submit(collect, *job) for job in jobs]
        return [task.result() for task in tasks]


def paired(data):
    draws = np.random.default_rng(20261128).integers(0, len(SEEDS), size=(10000, len(SEEDS)))
    samples, summaries = [], []
    for chunk in CHUNKS:
        for scenario in SCENARIOS:
            for mode, baseline in CONTRASTS:
                rows = [(data[chunk, scenario, seed, mode], data[chunk, scenario, seed, baseline])
                        for seed in SEEDS]
                improvements = np.array([cct_improvement(a["cct_ms"], b["cct_ms"]) for a, b in rows])
                for (a, b), improvement in zip(rows, improvements):
                    samples.append(dict(chunk=chunk, scenario=scenario, seed=a["seed"], treatment=mode,
                                        baseline=baseline, cct_ms=a["cct_ms"],
                                        baseline_cct_ms=b["cct_ms"], improvement_pct=improvement))
                low, high = median_bootstrap_interval(improvements, draws)
                summaries.append(dict(chunk=chunk, scenario=scenario, treatment=mode, baseline=baseline,
                                      wins=int(np.sum(improvements > 0)), n=len(SEEDS),
                                      median_pct=np.median(improvements), ci_low=low, ci_high=high))
    return samples, summaries


def format_chunks(ax):
    ax.set_xticks(range(len(CHUNKS)), SIZE_LABELS)
    ax.grid(axis="y", alpha=.2)


def scaling(out, data):
    fig, axes = plt.subplots(2, 2, figsize=(10, 7.6), sharex=True, sharey=True, layout="constrained")
    for ax, scenario in zip(axes.flat, SCENARIOS):
        for mode, label, color, style in zip(MODES, LABELS, COLORS, STYLES):
            values = [[data[chunk, scenario, seed, mode]["cct_ms"] for seed in SEEDS] for chunk in CHUNKS]
            middle = [median(v) for v in values]
            ax.plot(range(len(CHUNKS)), middle, color=color, ls=style, marker="o", ms=4, label=label)
        ax.set_title(scenario.capitalize())
        format_chunks(ax)
    handles, labels = axes[0, 0].get_legend_handles_labels()
    fig.legend(handles, labels, loc="outside lower center", ncol=3, frameon=False)
    fig.supylabel("Median collective completion time (ms)")
    fig.suptitle("Profile F completion time across chunk sizes")
    fig.savefig(out / "cct-scaling.pdf")
    plt.close(fig)


def paired_plot(out, estimates):
    fig, axes = plt.subplots(2, 2, figsize=(10, 7), sharex=True, sharey=True, layout="constrained")
    names = ("Local shared vs. egress shared", "Local separated vs. egress separated",
             "Local shared vs. ConWeave", "Local separated vs. ConWeave",
             "Local separated vs. local shared")
    markers = ("o", "s", "D", "^", "v")
    colors = ("#0073a8", "#b85a0e", "#548fb2", "#e18a50", "#555555")
    for ax, scenario in zip(axes.flat, SCENARIOS):
        for i, ((mode, base), label, marker, color) in enumerate(zip(CONTRASTS, names, markers, colors)):
            rows = [r for r in estimates if r["scenario"] == scenario and
                    (r["treatment"], r["baseline"]) == (mode, base)]
            x = np.arange(len(CHUNKS)) + (i - 2) * .11
            center = np.array([r["median_pct"] for r in rows])
            lower = center - [r["ci_low"] for r in rows]
            upper = [r["ci_high"] for r in rows] - center
            ax.errorbar(x, center, yerr=[lower, upper], fmt=marker, color=color, capsize=2, ms=4, label=label)
        ax.axhline(0, color="0.4", lw=.8)
        ax.set_title(scenario.capitalize())
        format_chunks(ax)
    handles, labels = axes[0, 0].get_legend_handles_labels()
    fig.legend(handles, labels, loc="outside lower center", ncol=2, frameon=False)
    fig.supylabel("Paired CCT improvement (%)")
    fig.suptitle("Median paired effects with 95% bootstrap intervals")
    fig.savefig(out / "paired-cct.pdf")
    plt.close(fig)


def mechanisms(out, data):
    with PdfPages(out / "mechanisms.pdf") as pdf:
        indices = (2, 5, 6, 7, 8)
        for scenario in SCENARIOS:
            fig, axes = plt.subplots(3, 4, figsize=(13, 8.5), sharex=True, layout="constrained")
            for ax, (metric, title) in zip(axes.flat, METRICS.items()):
                for i in indices:
                    middle = []
                    for chunk in CHUNKS:
                        values = [data[chunk, scenario, seed, MODES[i]][metric] for seed in SEEDS]
                        samples = [v for v in values if v is not None]
                        middle.append(median(samples) if samples else np.nan)
                    ax.plot(range(len(CHUNKS)), middle, color=COLORS[i], ls=STYLES[i],
                            marker="o", ms=3, label=LABELS[i])
                ax.set_title(title, fontsize=9)
                format_chunks(ax)
            handles, labels = axes[0, 0].get_legend_handles_labels()
            fig.legend(handles, labels, loc="outside lower center", ncol=5, frameon=False)
            fig.suptitle(f"Profile F mechanism metrics · {scenario} · medians over ten seeds")
            pdf.savefig(fig)
            plt.close(fig)


def runtime(out, rows):
    fig, ax = plt.subplots(figsize=(8, 4), layout="constrained")
    values = [[r["wall_seconds"] for r in rows if r["chunk"] == chunk] for chunk in CHUNKS]
    ax.boxplot(values, widths=.45, showfliers=True)
    limit, = {r["timeout_seconds"] for r in rows}
    ax.axhline(limit, color="#d55e00", ls="--", label=f"{limit} s simulator timeout")
    ax.set_xticks(range(1, len(CHUNKS) + 1), SIZE_LABELS)
    ax.set_ylabel("Case wall-clock time (seconds)")
    ax.set_yscale("log")
    ax.set_title("Wall-clock runtime by chunk size")
    ax.legend(frameon=False)
    ax.grid(axis="y", alpha=.2)
    fig.savefig(out / "wall-clock.pdf")
    plt.close(fig)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("sweep", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--workers", type=int, default=4)
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)
    rows = collect_matrix(args.sweep, args.workers)
    data = {(r["chunk"], r["scenario"], r["seed"], r["treatment"]): r for r in rows}
    samples, estimates = paired(data)
    write_csv(args.output / "per-run.csv", rows)
    write_csv(args.output / "paired-cct.csv", samples)
    write_csv(args.output / "paired-summary.csv", estimates)
    scaling(args.output, data)
    paired_plot(args.output, estimates)
    mechanisms(args.output, data)
    runtime(args.output, rows)
    print(f"Plotted {len(rows)} runs and {len(samples)} paired comparisons in {args.output}")


if __name__ == "__main__":
    main()
