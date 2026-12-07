"""Analyze the CSE 599 asymmetric fabric sweep.

Reads every run made by scripts/run_asym_sweep.sh, adds the straggler
metrics from analysis/straggler_analysis.py and writes:

  runs.csv            one row per run (CCT, ConWeave counters, straggler metrics)
  median-cct.csv      median CCT for every chunk / link / scenario / treatment
  paired.csv          paired CCT comparisons with bootstrap 95% intervals
  fig-*.pdf / .png    figures used in the report and slides

Paired improvement = 100 * (reference CCT - tested CCT) / reference CCT,
using the same chunk, link speed, scenario and seed. Positive means the
tested design finished faster. The interval is a percentile bootstrap of
the median over seeds (10,000 resamples, fixed RNG seed). With 10 seeds
these intervals are rough, so I also report wins out of 10.

Usage:
  python3 -m analysis.analyze_asym_sweep SWEEP_DIR OUT_DIR
"""

import argparse
import csv
import statistics
from collections import defaultdict
from pathlib import Path

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

from analysis.straggler_analysis import analyze_run
from analysis.common.paired_metrics import cct_improvement, median_bootstrap_interval

SCENARIOS = ["clean", "hotspot", "skew", "both"]
LINKS = ["10", "5", "2.5"]

# short names used in tables and figures
SHORT = {
    "dcqcn": "ECMP",
    "conweave": "CW",
    "conweave-cap": "CW-Cap",
    "conweave-symphony": "CW+Sym shared",
    "conweave-symphony-separated": "CW+Sym sep",
    "conweave-symphony-separated-cap": "CW+Sym sep + Cap",
    "conweave-symphony-egress-alpha": "CW+LA shared",
    "conweave-symphony-egress-alpha-separated": "CW+LA sep",
    "conweave-symphony-egress-alpha-separated-cap": "CW+LA sep + Cap",
}

# (tested, reference) pairs. At 10 Gb/s a -cap design is the same as its
# base design, so the base run is used as the -cap run there.
COMPARISONS = [
    ("conweave-cap", "conweave"),
    ("conweave-symphony-separated-cap", "conweave-symphony-separated"),
    ("conweave-symphony-egress-alpha-separated-cap", "conweave-symphony-egress-alpha-separated"),
    ("conweave-symphony-separated", "conweave-symphony"),
    ("conweave-symphony-egress-alpha-separated", "conweave-symphony-egress-alpha"),
    ("conweave-symphony", "conweave"),
    ("conweave-symphony-egress-alpha-separated", "conweave"),
    ("conweave-symphony-egress-alpha-separated-cap", "conweave"),
]

# colors from a CVD-checked categorical palette (validated with the
# dataviz validate_palette.js script); markers keep series apart in print
BLUE, ORANGE, AQUA, VIOLET, GRAY = "#257de0", "#f47230", "#00b894", "#6a4ce2", "#8a8a8a"


def load_runs(sweep):
    rows = []
    for summary in sorted(sweep.glob("chunk-*/link-*/seed-*/summary.csv")):
        seed_dir = summary.parent
        link = seed_dir.parent.name.split("-", 1)[1]
        chunk = int(seed_dir.parent.parent.name.split("-", 1)[1])
        with open(summary) as f:
            for r in csv.DictReader(f):
                run_dir = seed_dir / r["scenario"] / r["treatment"]
                row = {
                    "chunk": chunk, "link_gbps": link, "scenario": r["scenario"],
                    "seed": int(r["seed"]), "treatment": r["treatment"],
                    "cct_ms": int(r["cct_ns"]) / 1e6,
                    "notify": int(r["notify"]), "reroutes": int(r["reroutes"]),
                    "queue_marks": int(r["queue_marks"]),
                    "symphony_marks": int(r["symphony_marks"]),
                    "capacity_tie_breaks": int(r.get("capacity_tie_breaks") or 0),
                }
                row.update(analyze_run(run_dir))
                rows.append(row)
    # check that every status file says completed
    for status in sweep.glob("chunk-*/link-*/seed-*/run-status.csv"):
        with open(status) as f:
            bad = [r for r in csv.DictReader(f) if r["status"] != "completed"]
        if bad:
            raise SystemExit(f"incomplete runs in {status}")
    return rows


def write_csv(path, rows):
    with open(path, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)


def cct_lookup(rows):
    cct = {}
    for r in rows:
        cct[(r["chunk"], r["link_gbps"], r["scenario"], r["seed"], r["treatment"])] = r["cct_ms"]
    # at 10 Gb/s the -cap design is identical to the base design
    for key, value in list(cct.items()):
        chunk, link, scenario, seed, t = key
        if link == "10":
            cct.setdefault((chunk, link, scenario, seed, t + "-cap"), value)
    return cct


def paired_table(rows):
    cct = cct_lookup(rows)
    rng = np.random.default_rng(599)
    out = []
    for chunk in sorted({r["chunk"] for r in rows}):
        seeds = sorted({r["seed"] for r in rows if r["chunk"] == chunk})
        draws = rng.integers(0, len(seeds), size=(10000, len(seeds)))
        for link in LINKS:
            for scenario in SCENARIOS:
                for tested, ref in COMPARISONS:
                    imp = []
                    for s in seeds:
                        a = cct.get((chunk, link, scenario, s, tested))
                        b = cct.get((chunk, link, scenario, s, ref))
                        if a is not None and b is not None:
                            imp.append(cct_improvement(a, b))
                    if len(imp) != len(seeds):
                        continue
                    low, high = median_bootstrap_interval(imp, draws)
                    out.append({
                        "chunk": chunk, "link_gbps": link, "scenario": scenario,
                        "tested": tested, "reference": ref,
                        "median_pct": round(statistics.median(imp), 2),
                        "ci_low": round(low, 2), "ci_high": round(high, 2),
                        "wins": sum(x > 0 for x in imp), "losses": sum(x < 0 for x in imp),
                        "n": len(imp),
                    })
    return out


def median_table(rows):
    groups = defaultdict(list)
    for r in rows:
        groups[(r["chunk"], r["link_gbps"], r["scenario"], r["treatment"])].append(r)
    out = []
    for (chunk, link, scenario, t), g in sorted(groups.items()):
        out.append({
            "chunk": chunk, "link_gbps": link, "scenario": scenario, "treatment": t,
            "n": len(g),
            "median_cct_ms": round(statistics.median(x["cct_ms"] for x in g), 3),
            "median_straggler_gap_ms": round(statistics.median(x["straggler_gap_ms"] for x in g), 3),
            "median_transfer_slow_share": round(statistics.median(x["transfer_slow_share"] for x in g), 3),
            "median_straggler_slow_share": round(statistics.median(x["straggler_slow_share"] for x in g), 3),
            "median_notify": statistics.median(x["notify"] for x in g),
            "median_reroutes": statistics.median(x["reroutes"] for x in g),
        })
    return out


def style(ax):
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    ax.grid(axis="y", color="#e6e6e6", linewidth=0.6)
    ax.set_axisbelow(True)


def fig_cct_vs_link(medians, chunk, out):
    """Median CCT against spine link speed, one panel per scenario."""
    series = [("dcqcn", GRAY, "s"), ("conweave", BLUE, "o"),
              ("conweave-cap", ORANGE, "^"),
              ("conweave-symphony-egress-alpha-separated", AQUA, "D"),
              ("conweave-symphony-egress-alpha-separated-cap", VIOLET, "v")]
    m = {(r["link_gbps"], r["scenario"], r["treatment"]): r["median_cct_ms"]
         for r in medians if r["chunk"] == chunk}
    fig, axes = plt.subplots(1, 4, figsize=(7.2, 2.2), sharey=True)
    for ax, scenario in zip(axes, SCENARIOS):
        for t, color, marker in series:
            ys = []
            for link in LINKS:
                key = (link, scenario, t)
                if key not in m and link == "10" and t.endswith("-cap"):
                    key = (link, scenario, t[:-4])
                ys.append(m.get(key))
            ax.plot(range(3), ys, color=color, marker=marker, markersize=4,
                    linewidth=1.5, label=SHORT[t])
        ax.set_xticks(range(3))
        ax.set_xticklabels(["10", "5", "2.5"])
        ax.set_title(scenario, fontsize=9)
        ax.set_xlabel("slow link (Gb/s)", fontsize=8)
        ax.tick_params(labelsize=7)
        style(ax)
    axes[0].set_ylabel("median CCT (ms)", fontsize=8)
    axes[0].set_ylim(bottom=0)
    fig.legend(*axes[0].get_legend_handles_labels(), loc="upper center", ncol=5,
               fontsize=7, frameon=False, bbox_to_anchor=(0.5, 1.08))
    fig.tight_layout()
    save(fig, out / f"fig-cct-vs-link-{chunk // 1024}k")


def fig_paired(paired, comparisons, chunk, out, name, title):
    """Paired median improvement with bootstrap interval, by link speed and scenario."""
    colors = [BLUE, ORANGE, AQUA, VIOLET]
    markers = ["o", "^", "D", "v"]
    fig, axes = plt.subplots(1, 3, figsize=(7.2, 2.3), sharey=True)
    for ax, link in zip(axes, LINKS):
        for i, (tested, ref) in enumerate(comparisons):
            for j, scenario in enumerate(SCENARIOS):
                row = [r for r in paired if r["chunk"] == chunk and r["link_gbps"] == link
                       and r["scenario"] == scenario and r["tested"] == tested
                       and r["reference"] == ref]
                if not row:
                    continue
                r = row[0]
                x = j + (i - (len(comparisons) - 1) / 2) * 0.22
                ax.errorbar(x, r["median_pct"],
                            yerr=[[r["median_pct"] - r["ci_low"]], [r["ci_high"] - r["median_pct"]]],
                            fmt=markers[i], color=colors[i], markersize=4, linewidth=1,
                            capsize=2, label=f"{SHORT[tested]} vs {SHORT[ref]}" if j == 0 else None)
        ax.axhline(0, color="#666666", linewidth=0.8)
        ax.set_xticks(range(4))
        ax.set_xticklabels(SCENARIOS, fontsize=7)
        ax.set_title(f"slow link {link} Gb/s" if link != "10" else "symmetric (10 Gb/s)", fontsize=9)
        ax.tick_params(labelsize=7)
        style(ax)
    axes[0].set_ylabel("paired CCT gain (%)", fontsize=8)
    fig.legend(*axes[0].get_legend_handles_labels(), loc="upper center",
               ncol=len(comparisons), fontsize=7, frameon=False, bbox_to_anchor=(0.5, 1.08))
    fig.suptitle(title, fontsize=0.1, alpha=0)  # title lives in the LaTeX caption
    fig.tight_layout()
    save(fig, out / name)


def fig_stragglers(medians, chunk, out):
    """Where stragglers send their bytes and how long they hold up a step."""
    ts = [("conweave", BLUE, "o"), ("conweave-cap", ORANGE, "^"),
          ("conweave-symphony-egress-alpha-separated", AQUA, "D"),
          ("conweave-symphony-egress-alpha-separated-cap", VIOLET, "v")]
    m = {(r["link_gbps"], r["scenario"], r["treatment"]): r
         for r in medians if r["chunk"] == chunk}
    fig, axes = plt.subplots(1, 2, figsize=(7.2, 2.3))
    for t, color, marker in ts:
        gap, share = [], []
        for link in LINKS:
            key = (link, "clean", t)
            if link == "10" and t.endswith("-cap"):
                key = (link, "clean", t[:-4])
            row = m.get(key)
            gap.append(row["median_straggler_gap_ms"] if row else None)
            share.append(row["median_straggler_slow_share"] if row else None)
        axes[0].plot(range(3), gap, color=color, marker=marker, markersize=4,
                     linewidth=1.5, label=SHORT[t])
        axes[1].plot(range(3), share, color=color, marker=marker, markersize=4,
                     linewidth=1.5, label=SHORT[t])
    axes[0].set_ylabel("total straggler gap (ms)", fontsize=8)
    axes[1].set_ylabel("straggler bytes on spine 15", fontsize=8)
    for ax in axes:
        ax.set_xticks(range(3))
        ax.set_xticklabels(["10", "5", "2.5"])
        ax.set_xlabel("spine-15 link speed (Gb/s), clean scenario", fontsize=8)
        ax.tick_params(labelsize=7)
        ax.set_ylim(bottom=0)
        style(ax)
    fig.legend(*axes[0].get_legend_handles_labels(), loc="upper center", ncol=4,
               fontsize=7, frameon=False, bbox_to_anchor=(0.5, 1.08))
    fig.tight_layout()
    save(fig, out / f"fig-stragglers-{chunk // 1024}k")


def save(fig, stem):
    fig.savefig(f"{stem}.pdf", bbox_inches="tight")
    fig.savefig(f"{stem}.png", dpi=200, bbox_inches="tight")
    plt.close(fig)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("sweep", type=Path)
    parser.add_argument("out", type=Path)
    args = parser.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)

    rows = load_runs(args.sweep)
    write_csv(args.out / "runs.csv", rows)
    medians = median_table(rows)
    write_csv(args.out / "median-cct.csv", medians)
    paired = paired_table(rows)
    write_csv(args.out / "paired.csv", paired)
    print(f"{len(rows)} runs, {len(paired)} paired comparisons")

    for chunk in sorted({r["chunk"] for r in rows}):
        fig_cct_vs_link(medians, chunk, args.out)
        fig_paired(paired, COMPARISONS[:3], chunk, args.out,
                   f"fig-cap-paired-{chunk // 1024}k", "CW-Cap vs its base design")
        fig_paired(paired, [COMPARISONS[3], COMPARISONS[4]], chunk, args.out,
                   f"fig-separated-paired-{chunk // 1024}k", "separated vs shared NOTIFY")
        fig_stragglers(medians, chunk, args.out)


if __name__ == "__main__":
    main()
