# Profile F experiment inventory

Profile F is the main evaluation workload. It uses an eight-rank,
rack-interleaved ring on two ToRs and two equal-cost spines. The four scenarios
are **clean**, **hotspot**, **skew**, and **both** (hotspot plus skew). See the
[workload and runner guide](profile-f.md) for topology, treatment selectors, and
commands.

## Main performance experiments

| Experiment | Settings and comparisons | Recorded runs |
| --- | --- | ---: |
| [Original five-treatment evaluation](profile-f-seeds-1-10.md) | 512 KiB, four scenarios, seeds 1–10. ECMP + DCQCN, ECMP + original Symphony, standalone ConWeave, and the two original combinations with shared or separated feedback. | 200 |
| Initial larger-chunk sweeps | 1, 2, and 4 MiB, four scenarios, seeds 1–3, same five treatments. Standalone ConWeave beat both original combinations in all matched runs at 2 and 4 MiB. | 180 summary rows |
| Nine-treatment matrix | 512 KiB, 1, 2, and 4 MiB, four scenarios, seeds 1–10. Adds egress-aware marking and egress-aware local alpha adaptation, each with shared and separated feedback. | 1,440 completed |
| Scaled rank-delay sweep | Standalone ConWeave and both local-alpha combinations, skew-only and hotspot + skew. The fixed-delay comparison comes from the nine-treatment matrix. See the delay table below. | 96 completed scaled-delay runs |
| Background-volume sweep | 4 MiB collective chunks, hotspot only, 4 and 16 MiB of background **per flow**, seeds 1–10, same three treatments. The matching 8 MiB point comes from the nine-treatment matrix. | 60 completed extension runs |
| Crossed rank-delay and background-volume sweep | 4 MiB collective chunks, hotspot + skew, 250 and 2,000 µs at both 8 and 16 MiB of background per flow. The two 8 MiB cells reuse existing runs. See the [paired delay figure](../analysis/figures/profile-f-crossed-4MiB/delay-by-background.pdf). | 60 completed extension runs |

Counts describe individual batches. Some settings were repeated across batches,
and several comparisons reuse existing runs.

### Rank-delay settings

The delay is injected at one rank after the predecessor ACK for each of 13
dependent transfers. Each comparison holds chunk size fixed.

| Collective chunk | Fixed delay | Scaled delay | Matched seeds |
| --- | ---: | ---: | --- |
| 1 MiB | 250 µs | 500 µs | 1–3 |
| 2 MiB | 250 µs | 1,000 µs | 1–3 |
| 4 MiB | 250 µs | 2,000 µs | 1–10 |

At 4 MiB, going from 250 to 2,000 µs made standalone ConWeave slower in all
10 skew-only seeds. With the hotspot enabled at 8 MiB per flow, standalone
ConWeave sped up in six seeds and slowed down in four. The two local-alpha
variants beat standalone ConWeave in six seeds each at the longer delay with
the hotspot enabled. In the hotspot-only volume sweep, both local-alpha
variants still usually beat ConWeave at 16 MiB per flow, with smaller median
paired gains than at 8 MiB.

The crossed comparison tests whether increasing background volume changes
the **within-seed effect of increasing rank delay**, for each treatment.
The 500 and 1,000 µs settings belong to the 1 and 2 MiB scaled-delay runs.

## Validation and diagnostics

- [Standalone and integration checks](profile-f-validation.md) cover the hotspot,
  skew, shared-CE smoke tests, and packet marking provenance.
- The [four-treatment pilot](profile-f-four-treatment-pilot.md) and
  [separated-feedback pilot](profile-f-separated-feedback.md) document the seed-1
  comparisons that preceded the original 200-run evaluation.
- The [ordering audit](profile-f-ordering-audit.md) follows sequence gaps, VOQ
  timer flushes, and transport recovery in selected runs.
- The [4 MiB finishing-chain traces](../analysis/figures/profile-f-delay-hotspot/matched-timelines.pdf)
  compare seeds 1–3 under both delays. They show faster service on ConWeave's
  finishing chains and the elimination of a local issue hold in seed 3.
- The [background-volume table figure](../analysis/figures/profile-f-background-volume/background-cct-table.pdf)
  shows the standalone 4 versus 16 MiB volume sweep.

## Saved batch directories

Paths below are relative to the simulator root. See the
[artifact index](experiment-artifacts.md) for saved results and fixtures.

| Batch | Output path |
| --- | --- |
| Initial 1, 2, and 4 MiB sweeps | `mix/output/profile-f-1MiB-FzgFt3`, `mix/output/profile-f-2MiB-WLK7Hb`, `mix/output/profile-f-4MiB-rJ1JBb` |
| Nine-treatment matrix and fixed-delay controls | `mix/output/profile-f-all-treatments-10seeds-Y0Vtxv` |
| Scaled delays | `mix/output/profile-f-scaled-skew-tzlRff` |
| Background-volume extension | `mix/output/profile-f-background-volume-fwiI8z` |
| Crossed comparison extension | `mix/output/profile-f-crossed-4MiB-9sV27g` |

The [experiment reference](experiment-reference.md) indexes the earlier Figure 4
reproduction, fabric and egress-scope studies, standalone ring checks, and
original ConWeave benchmarks.
