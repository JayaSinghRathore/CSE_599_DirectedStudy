"""Build paired CCT tables from a Profile F background volume sweep."""
import argparse
import csv
from collections import defaultdict
from pathlib import Path
from statistics import median

from analysis.common.paired_metrics import cct_improvement

TREATMENTS = {
    "conweave": "ConWeave",
    "conweave-symphony-egress-alpha": "Local alpha, shared CE",
    "conweave-symphony-egress-alpha-separated": "Local alpha, separated",
}


def save_figure(output, headers, rows):
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    figure, axis = plt.subplots(figsize=(12, max(2.8, 1.4 + 0.36 * len(rows))))
    axis.set_axis_off()
    axis.set_title("Profile F completion time by background volume",
                   loc="left", fontsize=15, fontweight="bold", pad=12)
    table = axis.table(cellText=rows, colLabels=headers, cellLoc="center",
                       colWidths=[.09, .13, .10, .23, .07, .13, .15, .10],
                       bbox=[0, 0, 1, 1])
    table.auto_set_font_size(False)
    table.set_fontsize(10)
    for (row, _), cell in table.get_celld().items():
        cell.set_edgecolor("white")
        if row == 0:
            cell.set_facecolor("#24465f")
            cell.set_text_props(color="white", weight="bold")
        else:
            cell.set_facecolor("#edf4f8" if row % 2 else "#f6f8fa")
    figure.text(.04, .035, "Gain and wins are paired against ConWeave at the same background volume.",
                fontsize=9)
    figure.tight_layout(rect=(.02, .10, .98, .98))
    for extension in ("pdf", "png"):
        figure.savefig(output / f"background-cct-table.{extension}", dpi=300)
    plt.close(figure)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("sweep", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    cells = defaultdict(dict)
    for path in sorted(args.sweep.glob("background-*MiB-per-flow/seed-*/summary.csv")):
        volume = int(path.parent.parent.name.split("-")[1][:-3])
        with path.open(newline="") as stream:
            for row in csv.DictReader(stream):
                treatment = row["treatment"]
                if treatment not in TREATMENTS:
                    continue
                key = (int(row["chunk"]), volume, row["scenario"], treatment)
                seed = int(row["seed"])
                if seed in cells[key]:
                    parser.error(f"duplicate run in {path} for {key}, seed {seed}")
                cells[key][seed] = int(row["cct_ns"])

    if not cells:
        parser.error("no background sweep summaries found")
    fields = ["chunk_mib", "background_mib_per_flow", "scenario", "treatment",
              "seeds", "median_cct_ms", "median_gain_pct", "wins"]
    table = []
    for chunk, volume, scenario in sorted({key[:3] for key in cells}):
        base = cells[chunk, volume, scenario, "conweave"]
        for treatment, label in TREATMENTS.items():
            values = cells[chunk, volume, scenario, treatment]
            if not base or values.keys() != base.keys():
                parser.error(f"unmatched seeds for {volume} MiB, {scenario}, {treatment}")
            gains = [cct_improvement(values[seed], base[seed]) for seed in values]
            table.append((chunk / 2**20, volume, scenario, label, len(values),
                          f"{median(values.values()) / 1e6:.3f}",
                          f"{median(gains):+.2f}" if treatment != "conweave" else "",
                          sum(gain > 0 for gain in gains) if treatment != "conweave" else ""))

    args.output.mkdir(parents=True, exist_ok=True)
    with (args.output / "background-cct.csv").open("w", newline="") as stream:
        writer = csv.writer(stream)
        writer.writerow(fields)
        writer.writerows(table)
    markdown = [
        "| Chunk (MiB) | Background (MiB/flow) | Scenario | Treatment | Seeds | Median CCT (ms) | Paired gain (%) | Wins |",
        "| ---: | ---: | --- | --- | ---: | ---: | ---: | ---: |",
        *["| " + " | ".join(map(str, row)) + " |" for row in table],
    ]
    (args.output / "background-cct.md").write_text("\n".join(markdown) + "\n")
    save_figure(args.output,
                ["Chunk (MiB)", "Background\n(MiB/flow)", "Scenario",
                 "Treatment", "Seeds", "Median CCT\n(ms)", "Paired gain (%)", "Wins"],
                table)


if __name__ == "__main__":
    main()
