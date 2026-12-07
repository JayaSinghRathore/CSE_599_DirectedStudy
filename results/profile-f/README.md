# Profile F ten-seed results

This bundle contains the existing 512 KiB evaluation. It covers four
scenarios (clean, hotspot, skew, and both), five treatments, and seeds 1–10.
Each comparison pairs results from the same scenario and seed.

| File | Contents |
| --- | --- |
| [run-summary.csv](run-summary.csv) | All 200 runs, including CCT in nanoseconds, step overlap, and routing and transport counters. |
| [paired-cct.csv](paired-cct.csv) | The 280 per-seed CCT comparisons. The CCT columns here are in milliseconds. |
| [paired-cct-summary.csv](paired-cct-summary.csv) | The 28 groups of paired comparisons, including median improvements, variability, and 95% bootstrap intervals. |
| [paired-cct-effects.pdf](paired-cct-effects.pdf) | Figure of the median paired CCT improvements and their uncertainty. |
| [paired-cct-effects-labeled.pdf](paired-cct-effects-labeled.pdf) ([PNG](paired-cct-effects-labeled.png)) | The same comparisons, labeled with the 512 KiB chunk size, seeds 1–10, sign convention, color legend and wins out of 10. |
| [paired-cct-table.md](paired-cct-table.md) | Table of the plotted medians, 95% intervals and wins for all 28 comparisons. |

Positive `improvement_pct` means the variant completed faster. It is
`100 × (1 − variant CCT / baseline CCT)`.

Both combined treatments beat both ECMP baselines in all 40 matched pairs,
with median gains of 20–33%. Neither consistently beats standalone ConWeave:
with rank skew, ConWeave was faster in 8 of 10 seeds against shared CE and
9 of 10 against separated feedback. Separated feedback beat shared CE in 20
of 40 pairs, and every interval for that comparison includes zero, which does
not show that the two are equivalent. These results apply to 512 KiB chunks.

The CSVs and `paired-cct-effects.pdf` were copied from
`analysis/figures/profile-f-seeds-1-10/`. The labeled figure and the table are
regenerated from `paired-cct-summary.csv` with
`python3 -m analysis.plot_profile_f_512k_paired`.
The full run logs and packet traces stay in the local artifact trees.
The source checkout includes the [runner](../../analysis/run_profile_f.py)
and the [sweep analyzer](../../analysis/historical/profile_f/analyze_profile_f_sweep.py).
