# Mechanism analysis

Use these selected traces to motivate the gate and local-alpha changes
and illustrate what feedback can do. Use
[main-evaluation/mechanism-metrics.csv](../main-evaluation/mechanism-metrics.csv)
for the population-level paired mechanism panels. Diagnostic cases and
replays supply no new rows to the primary manifest.

| Curated files | Original source and scope |
| --- | --- |
| `mark-provenance/` | `analysis/figures/profile-f-five-treatment/`. Original 512 KiB Profile F, seed 1, four scenarios, original five treatments. Pilot summary and port data accompany selected Symphony-exclusion decisions, including actual forwarded outcomes. |
| `feedback-suppression/` | `analysis/figures/profile-f-seeds-1-10/`. Original 512 KiB scenario sweep, seeds 1–10. Time-aligned suppression windows and seed-5 decision and physical feedback traces. Windows within a run can share a path and cannot be treated as independently randomized. |
| `mark-queues.csv` | `analysis/figures/profile-f-4mib-clean-seed2-mark-queues.csv`. Actual marks in clean seed 2, 4 MiB, original combined treatments, both policies. Records exact mark-time earlier-step packets/bytes and per-step occupancy on the affected egress. Queue state cannot establish future sender readiness. |
| `alpha-windows/` | `analysis/figures/profile-f-egress-alpha-experiment/`. 4 MiB hotspot, seeds 1 and 3, shared CE, egress gate fixed. Switch-wide and temporary local adaptation, with per-window total/numerator/alpha, mark counts and finishing chains. Keep the two seeds together. The temporary build recipe is `archive/profile-f/build_profile_f_egress_alpha_experiment.py`; exact revision is unknown. |
| `egress-hotspot/` | `analysis/figures/profile-f-4mib-hotspot-seeds-1-3/`. Selected 4 MiB hotspot comparisons of ConWeave, original and egress-aware combinations, including mark bins and critical transfers. |
| `delay-hotspot/` | `analysis/figures/profile-f-delay-hotspot/`. 4 MiB hotspot + skew, seeds 1–3, 250 and 2,000 µs with 8 MiB per background flow. ConWeave and both local-alpha variants. Compact activity, fabric windows, pacing and dependency-chain observations. Source performance runs are already in main and scaled-delay. |

The Profile F topology and default perturbations apply except for the
explicit delay variation. These inputs are selected case studies with
limited coverage. Use exact counts, times or rates to describe them,
and leave population estimates to the matched matrix. A mark-to-path
sequence does not establish a counterfactual CCT gain.
