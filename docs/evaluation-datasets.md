# Evaluation datasets

## Canonical compact bundle

Use [results/final-evaluation](../results/final-evaluation/README.md) for the
final analysis. Its [master manifest](../results/final-evaluation/manifest.csv)
contains **1,816 unique completed runs** across the ten-treatment matrix and
three sensitivity extensions. The bundle includes compact run summaries,
effective settings and input hashes, explicit control references, and selected
diagnostic and delivery-audit extracts. The raw paths below remain the
provenance for those extracts. Earlier snapshots remain available.

## Recommended sources

Use the **1,600-run Profile F matrix** for the main evaluation. Take the original
nine treatments from `mix/output/profile-f-all-treatments-10seeds-Y0Vtxv` and the
tenth from `mix/output/profile-f-ecmp-local-alpha-OJkOCL`. Join by chunk bytes,
scenario, seed, and treatment. Use the separate perturbation sweeps as
sensitivity analyses with the fixed controls identified below. Use packet
replays to explain observed mechanisms and validate delivery. Each replay
belongs to its original experimental cell.

Paths below are relative to the ns-3.19 root. Most raw outputs and some
generated analyses are local to the research checkout. The checked-in
`results/` bundles are portable snapshots of derived results.

## Shared Profile F configuration and provenance

The [Profile F workload](profile-f.md) is a single-NIC, eight-rank interleaved
ring `0,4,1,5,2,6,3,7` on two ToRs and two equal-cost spines with 10 Gb/s
links. There are 14 global logical steps, 112 transfers, and 104 dependent
releases. The four scenarios are clean, hotspot only, rank skew only, and
both. The default hotspot is two pinned 8 MiB flows through ToR 12, spine
14, and ToR 13, starting at 9.95 ms. The collective starts at 10 ms. Skew
is normally 250 µs at rank 1 after each predecessor ACK for steps 1–13.
Effective `scenario.txt`, `background.txt`, and run-status files record the
settings per run. The matrix uses DCQCN with a 1,000-byte packet payload,
RED map values 50/100/0.2 at 10 Gb/s, and PFC enabled. ConWeave uses the
40/16/80/1,000/500 µs reply slack, flush slack, path pause, connection
expiry, and default VOQ wait settings.

**Build provenance.** The original 200-run study records executable,
library, and input SHA-256 hashes in
`analysis/figures/profile-f-seeds-1-10/run-inputs.sha256`. The topology,
scenario template, and hotspot manifest hashes match the current files.
The input hashes do not identify the exact source revision. The later
Profile F batches have effective configs and status records but lack an
archived per-batch git SHA, dirty-tree diff, and binary hash. Git commit
`9ecaea3` records the integrated local-alpha implementation. The current
checkout contains additional working-tree changes, including ECMP local-alpha
support. These facts identify the implementation lineage but cannot establish
the exact build used for each saved run. Historical Symphony build records
are identified below.

## 1 · Primary final evaluation

| Dataset and location | Coverage and status | Available results and use |
| --- | --- | --- |
| Nine-treatment matrix · `mix/output/profile-f-all-treatments-10seeds-Y0Vtxv/bytes-*/seed-*` | 512 KiB, 1, 2, 4 MiB × four scenarios × seeds 1–10. ECMP/DCQCN, ECMP/original Symphony, standalone ConWeave, and ConWeave with original, egress-aware, or locally adaptive Symphony, each under shared or separated feedback. Default perturbations. **1,440 expected and completed**, zero failed or missing. | Raw configs, compact logs, transfer and dependency ledgers, port queues/utilization, mark counts, sender pacing/recovery, routing decisions, NOTIFYs and VOQs. `results/profile-f-all-treatments-10seeds/` and `analysis/figures/profile-f-all-treatments-10seeds/` contain CCT, paired estimates, mechanism plots and runtimes. Canonical source for these nine treatments. |
| ECMP + egress-aware Symphony with local alpha · `mix/output/profile-f-ecmp-local-alpha-OJkOCL/bytes-*/seed-*` | Same sizes, scenarios, seeds and perturbations. **160 expected and completed**, zero failed or missing. Effective configs match the ECMP/original control after excluding the output paths and the two intended Symphony settings. Background manifests match byte for byte. | Same runner telemetry. Canonical tenth treatment. `analysis/figures/profile-f-overall-cct/` contains the joined 1,600-row CCT CSV, median and quartile CSV, and ten-treatment graph. Its CSVs are derived views. |
| Scaled rank delay · `mix/output/profile-f-scaled-skew-tzlRff/bytes-*/seed-*` | `skew` and `both`; standalone ConWeave and both local-alpha combinations. 500 µs at 1 MiB and 1,000 µs at 2 MiB, seeds 1–3; 2,000 µs at 4 MiB, seeds 1–10. **96/96 completed**. Pair with the 250 µs matrix rows at the same size. Default background where enabled. | CCT, overlap, routing, queues, sender pacing, dependency releases. `analysis/figures/profile-f-scaled-skew/` covers the original three-seed comparison only. `analysis/figures/profile-f-delay-hotspot/` has seed 1–3 finishing-chain diagnostics. |
| Background volume · `mix/output/profile-f-background-volume-fwiI8z/background-{4,16}MiB-per-flow/seed-*` | 4 MiB chunks, hotspot only, no injected skew, seeds 1–10, same three treatments. 4 and 16 MiB per pinned flow, **60/60 completed**. Reuse 30 default 8 MiB matrix controls. | Standard telemetry. `analysis/figures/profile-f-background-volume/` has the paired table for the two extension volumes. Add the matching 8 MiB controls for the full sensitivity comparison. |
| Crossed delay and background volume · `mix/output/profile-f-crossed-4MiB-9sV27g/background-16MiB-per-flow/delay-{250,2000}us/seed-*` | 4 MiB chunks, hotspot + skew, seeds 1–10, same three treatments. **60/60 new runs completed** at 16 MiB per flow. Reuse 30 default matrix controls at 8 MiB/250 µs and 30 scaled-delay controls at 8 MiB/2,000 µs. | `analysis/figures/profile-f-crossed-4MiB/` has the 120-run join, paired interaction estimates and plot. All interaction intervals include zero. The hotspot-only volume runs belong to a different scenario. |

All five raw batches above had zero failed or missing runs in their listed
designs. I checked that every completed run contains 112 transfer rows and
104 dependency rows. The runner validates tuples, sizes, ACK-gated release
times and final completion. These checks establish modeled completion and
timing. Packet-level receiver accounting was audited on selected older runs
as described below.

## 2 · Mechanism analysis

| Dataset and location | Coverage, evidence and limits |
| --- | --- |
| Original five-treatment matrix · `analysis/figures/profile-f-five-treatment/`, `analysis/figures/profile-f-seeds-1-10/`, `results/profile-f/` | 512 KiB, four scenarios, five original treatments, seeds 1–10; **200/200**. Seed 1 supplies 20 cases; seeds 2–10 supply 180, with four extra detailed replays under `trace-seed-5/`. All 200 CCT values match the corresponding nine-treatment rows exactly. Retain the prior notification-cause, path-exclusion, suppression-window and counterfactual candidate analyses. Count each treatment cell once. [Study report](profile-f-seeds-1-10.md) |
| Egress-aware marking · `mix/output/profile-f-4MiB-egress-GZSk73`, `mix/output/profile-f-4MiB-egress-3seeds-r5NQC2`, `analysis/figures/profile-f-4mib-egress-3seeds/` | 4 MiB, clean and hotspot, both egress feedback modes with switch-wide alpha. Four initial summary rows and 12 three-seed rows; the 30-row analysis adds matched controls. The full matrix supersedes this for CCT. Retain exact per-step mark/queue files `analysis/figures/profile-f-4mib-clean-seed2-mark-queues.csv` and the corresponding PDFs, plus `analysis/figures/profile-f-4mib-hotspot-seeds-1-3/` for hotspot timing, marking windows and critical chains. These selected cases do not estimate event rates across all seeds. |
| Local alpha development · `analysis/figures/profile-f-egress-alpha-experiment/`, `analysis/figures/profile-f-4mib-local-alpha/` | Four temporary-build shared-CE observations for 4 MiB hotspot seeds 1 and 3, followed by a 60-row integrated 4 MiB analysis across four scenarios and seeds 1–3 with reused controls. Retain alpha windows, pacing and dependency traces. Use the integrated full matrix for performance estimates. The experimental build recipe is under `archive/profile-f/`. |
| Receiver ordering · `analysis/figures/profile-f-ordering/` | Original 512 KiB matrix: 14 affected runs, 42 gap notifications and 15 timer flushes. Five matching probe replays examined six flushes and verified cumulative delivery for 570 QPs. Keep the affected runs in analyses. Replay results establish that the observed fallback can recover without duplicate payload accounting; they do not constitute an exhaustive receiver audit of the larger matrices. [Ordering audit](profile-f-ordering-audit.md) |

## 3 · Implementation validation

- **Profile F smoke, pilot and regression fixtures** under `analysis/figures/`:
  `profile-f-initial`, `profile-f-seed1`, `profile-f-seed1-512k`,
  `profile-f-pilot`, `profile-f-pilot-complete`, `profile-f-four-treatment`,
  `profile-f-five-treatment`, `profile-f-quiet`, `profile-f-unloaded`,
  `profile-f-combined-smoke`, `profile-f-shared-ce-validation`,
  `profile-f-shared-ce-512k`, `profile-f-provenance`,
  `profile-f-provenance-control`, and `profile-f-separated-untraced`.
  The standalone, four-treatment, and five-treatment seed-1 matrices have
  12, 16 and 20 cases respectively per complete matrix. The early
  `profile-f-pilot` retains 12 scenarios without a summary manifest; use the
  completed fixtures for checks. These validate routing under load, ACK-gated
  scheduling, CE interpretation, metadata through VOQs, and trace neutrality.
  Use the [fixture and checksum index](experiment-artifacts.md) and
  [validation report](profile-f-validation.md).
- **Independent ring and two-flow checks** under `mix/output/`:
  `ring`, `ring-delayed`, `ring-ecmp`, `ring_all_reduce`, `ring_concurrent`,
  `symphony-check`, and `symphony_two_flow`. The four-rank sanity ring has
  24 transfers per iteration, with 64 KiB chunks in the retained delayed
  and ECMP configs. The concurrent directory has multiple jobs/iterations.
  The shared-egress two-flow experiment saves baseline and Symphony pacing
  CSVs and `throughput.pdf`. The historical artifacts have completion or
  throughput evidence but no common attempt/failure index.
  [Standalone checks](ring-validation.md) · [Historical ring suite](historical-ring-suite.md)

## 4 · Historical or superseded

| Dataset and location | Scope and reason to exclude from primary pool |
| --- | --- |
| Dedicated-rail Figure 4 · `mix/output/symphony_figure4/dedicated-rails/bytes-8000000` and `analysis/figures/symphony-figure4/` | The container archive holds **two** full-size seed-1 runs, DCQCN and adaptive Symphony. The research bundle includes a three-mode seed-1 comparison with late activation, two short smoke pairs, and a regression config. Its validation records 7,936 transfers per full-size run and matched hop assignments. Four flat 32-rank rings on dedicated 10 Gb/s NICs, rack-interleaved routing, 8,000,000-byte chunks. Keep CCT, overlap, activation/witness and resource plots as reproduction evidence. The fabric and workload differ from Profile F and the paper's exact configuration is unavailable. `build-identifiers.txt` stores binary/library hashes for the research bundle. [Figure 4 notes](symphony-figure4.txt) |
| Figure 4 workload/fabric alternatives · `analysis/figures/figure4-workload-diagnostics/bytes-262144` and `mix/output/figure4-workloads/bytes-{52488,524288}` | Archived **22/22** comparisons at 256 KiB nominal: A–D and E at 40 Gb/s, seeds 1–2, plus E at 20 Gb/s, seed 1; off/on. The two later C/D batches have **12 summary rows each**, seeds 1–3, off/on. The `bytes-52488` run is a distinct smaller input; C stripes 52,488 nominal bytes into 13,122-byte transfers. Keep bounds, traffic accounting, and phase validation for reproduction. Profile D models an 8×4 multidimensional schedule; it is neither the flat four-ring fabric nor Profile F. [Fabric report](figure4-workload-report.txt) |
| Standalone Profile D egress scope · `mix/output/symphony-scope`, `mix/output/symphony-scope-23`, `mix/output/symphony-scope-512`, `analysis/figures/symphony-scope/`, `analysis/figures/symphony-scope-sweep/` | ECMP/DCQCN, original Symphony, and egress-aware Symphony at 512 KiB, 1, 2, 4, 8 MiB (binary). **15 seed-1 + 30 seed-2/3 summary rows**. The separate nine-run 512 KiB detailed study validates 640 transfers per run and exact off/on trace reproduction against its controls. Keep scope decisions, port bins and rate tails. The `symphony-scope-512` output directory is empty. Earlier failed attempts cannot be counted from the final summaries. This study tests Profile D egress gating without local-alpha adaptation. [Scope report](symphony-egress-scope.txt) |
| Other Symphony paper comparisons · `analysis/figures/symphony-paper-comparison/` | 158 archived ring scenario/log pairs and six two-flow configurations, with per-stage CSVs, plots, validation and rerun commands. `build-identifiers.txt` records source commit `ad4b704d87988e560e11dcbeb1ece1dedbfd0fd2`, binary hashes, and compiler information. Uses 100 Gb/s native ring workloads for most stages, with study-specific chunk, gain, skew, contention, scale and seed settings. Iterations within a seed are correlated. A common failure/missing-run manifest is unavailable. Keep for historical comparisons. [Conditions and sample counts by panel](symphony-paper-comparison.txt) |
| Early larger Profile F sweeps (exact paths below) | Five original treatments, four scenarios and seeds 1–3 at each of 1, 2 and 4 MiB. All **180 summary CCTs** exactly match the corresponding full-matrix cells. These older outputs predate the current status schema. |
| Interrupted local-alpha sweep · `mix/output/profile-f-local-alpha-10seeds-uUfqFB` | Two local-alpha combinations, all four scenarios. At 512 KiB, **56 attempts** of the intended 80: **53 completed, three failed** at seed 7, and seeds 8–10 absent. Only **48** rows reached per-seed summary CSVs; five completed runs from seed 7 retain individual statuses. Use the complete main sweep. |
| Original ConWeave flow benchmarks · nine numeric folders under `mix/output/`: `259758061`, `315249113`, `32816176`, `370210218`, `559035410`, `593973256`, `644260169`, `867237342`, `891620409` | Effective configs use the 128-host 100 Gb/s leaf-spine, seed 1, and LB modes 0, 3, 6, or 9. These are flow workloads with input traces, FCT and network counters, plus selected slowdown/VOQ CDFs. They have no Profile F chunks or rank delays and no common completion manifest. Keep as upstream reference. [Benchmark guide](historical-conweave.md) |

Exact paths for the early larger sweeps are `mix/output/profile-f-1MiB-FzgFt3`,
`mix/output/profile-f-2MiB-WLK7Hb`, and `mix/output/profile-f-4MiB-rJ1JBb`.

## Open checks before final figures

- Record source/build provenance where recoverable. Without it, describe the
  late ECMP extension as a separately collected matched batch. A shared-control
  replay could check build comparability if figure approval requires it.
- Preserve the original run lists and report reordering outcomes. The
  nine-treatment matrix records 163 receiver sequence-gap notifications,
  with 10 in the volume extension, one in the scaled-delay extension, and
  six in the crossed extension. Counts are notifications, not missing bytes.
  The existing packet-by-packet correctness audit is limited to the original
  512 KiB cases. Selected larger/high-contention runs still lack a contiguous
  receiver-byte and final-ACK audit. Synthetic payload accounting also does
  not validate reduction arithmetic.
- Keep the ECMP contrast scoped to **egress gating plus local adaptation**.
  An ECMP egress-gating-only control is absent, so the ECMP data cannot
  isolate adaptation from gating. The ConWeave matrix supplies the
  within-routing comparison that holds gating fixed.
- Treat delay and volume sensitivity as secondary evidence. Proportional
  delays are paired within chunk size. The crossed comparison isolates
  250 versus 2,000 µs at 4 MiB and leaves intermediate delays at 4 MiB
  untested. Keep all ten seeds in each cell and report the interaction
  uncertainty.
