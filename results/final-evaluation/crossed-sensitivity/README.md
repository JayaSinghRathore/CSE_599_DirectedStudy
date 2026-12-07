# Crossed rank-delay and background-volume sensitivity

Raw source: `mix/output/profile-f-crossed-4MiB-9sV27g/background-16MiB-per-flow/delay-{250,2000}us/seed-*/`.
`runs.csv` contains **60/60** new runs. `reused-controls.csv` includes
**30 main matrix controls** at 8 MiB/250 µs and **30 scaled-delay
controls** at 8 MiB/2,000 µs. The two 16 MiB cells come from this directory.

Use 4 MiB chunks, hotspot + skew, seeds 1–10, standalone ConWeave
and both local-alpha policies. Cross 8 vs 16 MiB per pinned flow with
250 vs 2,000 µs at rank 1. Other workload parameters match the main
matrix. Use the compact summaries for CCT, overlap, queue and routing
counters. `paired-cct.csv` and `contrasts.csv` preserve the matched
CCT deltas, interactions and pointwise intervals from
`analysis/figures/profile-f-crossed-4MiB/`. The interaction is the
within-seed difference between long-minus-short CCT at 16 MiB and at
8 MiB. All three interaction intervals include zero. Two tested
levels per perturbation do not characterize intermediate settings.
The exact simulator build revision is unknown.
