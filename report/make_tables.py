"""Make the LaTeX tables for the report from results/cse599/*.csv.

Usage: python3 report/make_tables.py results/cse599 report/tables
"""

import csv
import sys
from pathlib import Path

res, out = Path(sys.argv[1]), Path(sys.argv[2])
out.mkdir(parents=True, exist_ok=True)

medians = list(csv.DictReader(open(res / "median-cct.csv")))
paired = list(csv.DictReader(open(res / "paired.csv")))
SC = ["clean", "hotspot", "skew", "both"]
LINKS = ["10", "5", "2.5"]

COLS = [("dcqcn", "ECMP"), ("conweave", "CW"), ("conweave-cap", "CW-Cap"),
        ("conweave-symphony", "Sym sh."), ("conweave-symphony-separated", "Sym sep"),
        ("conweave-symphony-egress-alpha-separated", "LA sep"),
        ("conweave-symphony-egress-alpha-separated-cap", "LA sep+Cap")]


def med(chunk, link, sc, t):
    for r in medians:
        if r["chunk"] == chunk and r["link_gbps"] == link and r["scenario"] == sc and r["treatment"] == t:
            return float(r["median_cct_ms"])
    if link == "10" and t.endswith("-cap"):
        return med(chunk, link, sc, t[:-4])
    return None


def cct_table(chunk, name):
    lines = [r"\begin{tabular}{@{}ll" + "r" * len(COLS) + "@{}}", r"\toprule",
             "Link & Scen. & " + " & ".join(c for _, c in COLS) + r" \\", r"\midrule"]
    for link in LINKS:
        for i, sc in enumerate(SC):
            vals = [med(chunk, link, sc, t) for t, _ in COLS]
            best = min((v for v in vals[1:] if v is not None), default=None)
            cells = []
            for v in vals:
                if v is None:
                    cells.append("--")
                elif v == best:
                    cells.append(r"\textbf{%.1f}" % v)
                else:
                    cells.append("%.1f" % v)
            label = (link + " G") if i == 0 else ""
            lines.append(f"{label} & {sc} & " + " & ".join(cells) + r" \\")
        if link != LINKS[-1]:
            lines.append(r"\midrule")
    lines += [r"\bottomrule", r"\end{tabular}"]
    (out / name).write_text("\n".join(lines) + "\n")


PAIRS = [("conweave-cap", "conweave", "CW-Cap vs CW"),
         ("conweave-symphony-separated-cap", "conweave-symphony-separated", "Sym sep+Cap vs Sym sep"),
         ("conweave-symphony-egress-alpha-separated-cap", "conweave-symphony-egress-alpha-separated", "LA sep+Cap vs LA sep"),
         ("conweave-symphony-egress-alpha-separated-cap", "conweave", "LA sep+Cap vs CW")]


def pair(chunk, link, sc, a, b):
    for r in paired:
        if (r["chunk"], r["link_gbps"], r["scenario"], r["tested"], r["reference"]) == (chunk, link, sc, a, b):
            return r
    return None


def cap_table(name):
    chunks = sorted({r["chunk"] for r in paired}, key=int)
    lines = [r"\begin{tabular}{@{}llrrrr@{}}", r"\toprule",
             r"Chunk, link & Comparison & clean & hotspot & skew & both \\", r"\midrule"]
    for chunk in chunks:
        for link in ["5", "2.5"]:
            for k, (a, b, label) in enumerate(PAIRS):
                cells = []
                for sc in SC:
                    r = pair(chunk, link, sc, a, b)
                    if r is None:
                        cells.append("--")
                    else:
                        cells.append("%+.1f (%s)" % (float(r["median_pct"]), r["wins"]))
                head = (f"{int(chunk)//1024} KiB" if int(chunk) < 1048576 else f"{int(chunk)//1048576} MiB") + f", {link} G" if k == 0 else ""
                lines.append(f"{head} & {label} & " + " & ".join(cells) + r" \\")
            lines.append(r"\midrule")
    lines[-1] = r"\bottomrule"
    lines.append(r"\end{tabular}")
    (out / name).write_text("\n".join(lines) + "\n")


cct_table("524288", "cct-512k.tex")
if any(r["chunk"] == "1048576" for r in medians):
    cct_table("1048576", "cct-1m.tex")
cap_table("cap-paired.tex")
print("tables written to", out)
