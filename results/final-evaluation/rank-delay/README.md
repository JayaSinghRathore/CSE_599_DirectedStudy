# Rank-delay sensitivity

Raw source: `mix/output/profile-f-scaled-skew-tzlRff/bytes-*/seed-*/`.
`runs.csv` contains all **96/96** scaled-delay runs. The comparison
reuses **96** 250 µs controls from [main-evaluation](../main-evaluation/README.md),
listed by run ID in `reused-controls.csv`.

At 1 MiB use 500 µs and seeds 1–3, at 2 MiB use 1,000 µs and seeds
1–3, and at 4 MiB use 2,000 µs and seeds 1–10. Each delay is applied
at rank 1 for its 13 dependent transfers. The treatments are standalone
ConWeave and both local-alpha feedback policies, with skew-only and
hotspot + skew scenarios. The latter uses the default 8 MiB per
background flow. Topology, offered collective workload, and transport
settings follow the main evaluation.

Use CCT (ns), peak and mean active logical steps, and queue/route counters
from the compact rows. Pair short versus long within each chunk, scenario,
treatment, and seed. The two smaller sizes have three pairs per cell.
The older `analysis/figures/profile-f-scaled-skew/` results cover only
seeds 1–3. The six ten-seed 4 MiB contrasts require these full rows.
The exact simulator build revision is unknown.
