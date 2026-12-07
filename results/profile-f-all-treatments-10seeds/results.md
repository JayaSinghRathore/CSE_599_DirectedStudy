# Profile F sweep results

The sweep completed **1,440 simulations** across four chunk sizes, four scenarios, nine treatments, and ten seeds per configuration. **Same-egress alpha adaptation produced its clearest gains at 2 MiB and 4 MiB.** It won 156 of 160 paired comparisons against switch-wide alpha at those sizes. Standalone ConWeave remained competitive, particularly at 4 MiB with rank skew alone. [Per-run data](per-run.csv) · [Paired estimates](paired-summary.csv)

## Experiment and comparisons

Profile F uses an eight-rank ring across a two-rack, two-spine fabric. The four scenarios cover clean traffic, a pinned background hotspot, a fixed 250 µs processing delay at one rank, and both perturbations. The sweep varies chunk size from 512 KiB to 4 MiB. It compares three standalone treatments and six ConWeave + Symphony variants spanning original marking, egress-aware marking, and egress-aware marking with local alpha adaptation. Each combination runs with shared CE and separated feedback. [Workload and treatment definitions](../../docs/profile-f.md)

Each CCT comparison pairs treatments at the same chunk size, scenario, and seed. A positive percentage means the variant finished faster. The paired figure shows the median of ten seed-level percentage changes with pointwise 95% bootstrap intervals. These intervals describe variability within each comparison. Win counts count matched runs. [800 paired comparisons](paired-cct.csv)

## Figure 1 · Completion time across all nine treatments

![Median collective completion time by chunk size, scenario, and treatment](cct-scaling.png)

The largest differences between treatments appear at 2 MiB and 4 MiB. For example, in the **2 MiB hotspot**, median CCT was **75.22 ms** for standalone ConWeave, **92.32 ms** for egress-aware Symphony with switch-wide alpha and shared CE, and **70.04 ms** for its local-alpha counterpart. Under separated feedback, local alpha moved the median from **91.20 ms to 69.53 ms**. These are treatment medians. Figure 2 derives its percentages from matched seeds. [Vector figure](cct-scaling.pdf)

## Figure 2 · Seed-matched completion-time changes

![Median paired completion-time improvements with bootstrap intervals](paired-cct.png)

| Chunk size | Local shared beats matched switch-wide | Local separated beats matched switch-wide | Local shared beats ConWeave | Local separated beats ConWeave |
| --- | ---: | ---: | ---: | ---: |
| 512 KiB | 29/40 | 25/40 | 29/40 | 31/40 |
| 1 MiB | 32/40 | 32/40 | 33/40 | 28/40 |
| 2 MiB | 39/40 | 38/40 | 35/40 | 34/40 |
| 4 MiB | 39/40 | 40/40 | 32/40 | 32/40 |

- **Local alpha against switch-wide alpha.** Across both feedback policies, all eight scenario-policy intervals at 2 MiB and all eight at 4 MiB lie above zero. Median paired gains range from **9.7% to 24.7% at 2 MiB** and **8.7% to 15.1% at 4 MiB**. At 512 KiB, the hotspot has the clearest gain under both policies. Several other small-chunk comparisons have intervals spanning zero.
- **Local alpha against standalone ConWeave.** The 2 MiB results show positive median gains in all four scenarios under both policies. At 4 MiB, both variants won **10/10** hotspot pairs. In skew alone, shared CE won **5/10** and separated feedback won **3/10**, with intervals spanning zero for both.
- **Separated feedback with local alpha.** Separation won **68 of 160** matched comparisons against local-alpha shared CE. It showed no consistent CCT gain. The 4 MiB skew-only comparison favored shared CE, with a **2.1% median slowdown** from separation and a pointwise interval of approximately **0.1% to 5.7% slower**. [Vector figure](paired-cct.pdf) · [Paired estimates](paired-summary.csv)

## Figure 3 · Marking, pacing, and routing

The four figures below show scenario-level medians for standalone ConWeave and the four egress-aware variants. Sender pacing averages the sampled rate setting weighted by transmitted packet count. Fabric utilization uses collective data traffic on the four ToR uplinks over each run's CCT window. Queue ECN counts include background traffic when present. Time from the last CNP to final ACK includes transmission and ACK delay after feedback. [Vector figures](mechanisms.pdf)

![Mechanism metrics for the clean scenario](mechanisms-1.png)

![Mechanism metrics for the hotspot scenario](mechanisms-2.png)

![Mechanism metrics for the skew scenario](mechanisms-3.png)

![Mechanism metrics for the combined scenario](mechanisms-4.png)

At **2 MiB**, local alpha reduced Symphony marks by a median of **549 events with shared CE** and **510 with separated feedback**, relative to the corresponding switch-wide-alpha runs. Median rate cuts fell by **435 and 391**, while pacing rose by **1.21 and 1.07 Gb/s**. Full-run fabric utilization rose by **13.59 and 13.17 percentage points**. These are paired medians pooled across the four scenarios, with 40 pairs per feedback policy.

At **4 MiB**, the median time from the last CNP to the final ACK fell by **2.65 ms with shared CE** and **3.06 ms with separation** among the per-run medians for notified flows. Queue ECN marks and forwarded reroutes generally increased relative to switch-wide adaptation. The faster completion occurred alongside reduced Symphony marking and faster pacing, with more ordinary congestion feedback. The full-run utilization metric also reflects the change in completion time because the collective payload is fixed within each comparison. The sweep supports the mechanism interpretation without isolating the contribution of each rate cut or reroute. [Per-run mechanism data](per-run.csv)

## Figure 4 · Wall-clock runtime and run completion

![Wall-clock time distributions and the common 120-second timeout](wall-clock.png)

| Chunk size | Completed cases | Median wall time | Maximum wall time |
| --- | ---: | ---: | ---: |
| 512 KiB | 360 | 2.77 s | 4.40 s |
| 1 MiB | 360 | 4.97 s | 7.95 s |
| 2 MiB | 360 | 9.23 s | 15.46 s |
| 4 MiB | 360 | 18.13 s | 28.18 s |

All 1,440 runs completed within the shared **120-second simulator timeout**. The counters recorded **163 receiver sequence-gap notifications across 59 completed cases**. Those cases are included in the figures and paired analysis. [Vector figure](wall-clock.pdf) · [Per-run status metrics](per-run.csv)

## Scope of the findings

The sweep holds the **250 µs delay** and background volume fixed as chunk size grows. At 10 Gb/s, the delay is about **60%** of the ideal serialization time of a 512 KiB chunk and **7.5%** of a 4 MiB chunk. The trends therefore describe larger transfers under the same absolute perturbations in this topology. The strongest finding is that local alpha improves on switch-wide alpha at 2 MiB and 4 MiB. Its gains over standalone ConWeave depend on the scenario, and separated feedback gives mixed CCT effects. [Plotting script](../../analysis/plot_profile_f_matrix.py)
