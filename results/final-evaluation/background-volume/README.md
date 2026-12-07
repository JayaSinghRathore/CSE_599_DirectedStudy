# Background-volume sensitivity

Raw source: `mix/output/profile-f-background-volume-fwiI8z/background-{4,16}MiB-per-flow/seed-*/`.
`runs.csv` contains **60/60** runs at 4 and 16 MiB per pinned
background flow. `reused-controls.csv` identifies **30** 8 MiB
controls from [main-evaluation](../main-evaluation/README.md).

Use 4 MiB collective chunks, hotspot-only, seeds 1–10, standalone
ConWeave and both local-alpha feedback policies. Both pinned flows
start at 9.95 ms and rank delay is zero. The topology and transport
match the main matrix. Use the compact CCT, overlap, queue and
routing fields for paired comparisons within each volume and seed.
`saved-summary.csv`, copied from
`analysis/figures/profile-f-background-volume/background-cct.csv`,
covers only the two added volumes. Include the 8 MiB references for
the three-level figure. Volume also affects background duration.
The exact simulator build revision is unknown.
