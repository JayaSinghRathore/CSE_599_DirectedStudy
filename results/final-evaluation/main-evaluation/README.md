# Main evaluation

**1,600/1,600 completed**, covering four chunks (512 KiB, 1, 2, 4 MiB),
four scenarios (clean, hotspot, skew, both), and seeds 1–10.

Raw sources under `mix/output/`:

- `profile-f-all-treatments-10seeds-Y0Vtxv/bytes-*/seed-*/` supplies
  1,440 runs for ECMP + DCQCN, ECMP + original Symphony, standalone
  ConWeave, and ConWeave with original, egress-aware, or local-alpha
  Symphony, each combined design under shared or separated feedback.
- `profile-f-ecmp-local-alpha-OJkOCL/bytes-*/seed-*/` supplies 160
  ECMP + egress-aware Symphony with local-alpha runs. This contrast
  changes gating and adaptation together.

The 10 Gb/s fabric, eight-rank interleaved ring, and default
perturbations are documented in the [bundle README](../README.md)
and [workload guide](../../../docs/profile-f.md). Delay is 250 µs
at rank 1 where enabled, and hotspot traffic uses two 8 MiB flows.

- `runs.csv` holds merged compact runner summaries.
- `per-seed-cct.csv` and `median-cct.csv` retain the ten-treatment
  CCT join, with quartiles in the latter. Raw summary and derived CCTs
  agree exactly. Original source: `analysis/figures/profile-f-overall-cct/`.
- `mechanism-metrics.csv` retains the nine-treatment derived metrics
  from `results/profile-f-all-treatments-10seeds/per-run.csv`. Includes
  peak ToR alpha, mean active steps, sender cut counts, packet-weighted
  sampled pacing (Gb/s), collective-data fabric utilization (%), and
  time from the last CNP to ACK (ms). Alpha can be unavailable, and
  utilization incorporates CCT in the denominator. The ECMP extension
  has runner summaries but was excluded from that nine-treatment analysis.
- `paired-cct.csv` and `paired-summary.csv` preserve existing nine-treatment
  estimates from the same results directory. Use `per-seed-cct.csv` for
  additional stage and ECMP contrasts in the approved plan.

This is the primary source for performance figures. No controls are added
from earlier studies. The 200 original and 180 older large-chunk CCTs
match corresponding cells exactly, so retain them only for their
diagnostic or historical use. Exact run build revisions are unknown.
