# Final evaluation figure plan

**Recommended order:** validate standalone Symphony and introduce Profile F →
test the shared-feedback hypothesis → motivate the two design changes →
isolate their CCT effects → examine mechanism counters → compare the final
variants with standalone ConWeave → test the modified design under ECMP →
vary delay and background volume independently.

This is a selection plan for review. Numerical findings below come from the
currently verified datasets. If a frozen-build rerun is approved and passes
the matching checks, update the figures and numerical statements together.
See the [dataset inventory](evaluation-datasets.md) for eligibility and build
provenance. All paths below are relative to the ns-3.19 root.

## Sources and statistical conventions

Use [results/final-evaluation](../results/final-evaluation/README.md) as the
canonical input for figure generation. The raw and original-analysis paths
in the figure cards below identify provenance and possible figure reuse.
The table maps figures to the files that travel with the final data bundle.

| Alias | Canonical compact data under `results/final-evaluation/` |
| --- | --- |
| **M** | `main-evaluation/runs.csv` for runner summaries, `mechanism-metrics.csv` for the nine-treatment derived metrics, and `{paired-cct,paired-summary}.csv` for the existing contrasts. |
| **E** | The `symphony-egress-alpha` rows in `main-evaluation/runs.csv`. The M+E join is `main-evaluation/{per-seed-cct,median-cct}.csv`. |
| **D** | `rank-delay/{runs,reused-controls}.csv`. Join control IDs to the main matrix. |
| **V** | `background-volume/{runs,reused-controls}.csv`. The derived `saved-summary.csv` covers the 4 and 16 MiB extensions. |
| **X** | `crossed-sensitivity/{runs,reused-controls,paired-cct,contrasts}.csv`. Use control IDs to resolve the two 8 MiB cells from M and D. |
| **P** | `mechanism-analysis/mark-provenance/` and `feedback-suppression/` for the original feedback study. `implementation-validation/original-sweep/` and `ordering/` contain the original completion data and packet audit. |

Figure 1 uses `inputs/` and `implementation-validation/two-flow/`. Figure 3
uses `mechanism-analysis/mark-queues.csv` and `alpha-windows/`. The historical
Figure 4 appendix inputs are in `implementation-validation/figure4/`.

Unless specified, the M and E figures use four scenarios (clean, hotspot, skew,
both), four chunks (512 KiB, 1, 2, 4 MiB), and seeds 1–10. Their defaults are
250 µs rank delay per dependent transfer and two 8 MiB background flows where
enabled. Treatment names follow the [runner guide](profile-f.md). “Local
alpha” means egress-aware marking combined with same-egress alpha adaptation.

For CCT contrasts, pair by chunk, scenario, and seed, and keep the two
feedback policies matched where relevant. Plot the median of per-seed gains
`100 × (1 − variant CCT / baseline CCT)`, with positive values meaning faster.
Use pointwise 95% percentile bootstrap intervals over matched seeds. Retain
the existing 10,000-resample convention for M contrasts and the 20,000-resample
estimates already saved for X. The ECMP intervals quoted below use 10,000
seed resamples. Treat win counts as descriptive. Avoid pooling seeds across
scenarios as if the observations were independent, interpreting pointwise
intervals as simultaneous guarantees, or dropping runs with receiver gaps.

## Main figures

### 1 · Experimental setup and standalone Symphony validation

- **Question.** Does original Symphony give a lagging flow more service on
  a shared egress, and where do the two feedback loops enter Profile F?
- **Sources and coverage.** `mix/output/symphony_two_flow/{baseline,symphony}_throughput.csv`
  and each mode's `scenario.txt`, `fct.txt`, and `collective.log`.
  DCQCN versus original Symphony with fixed alpha and k=0.01, seed 1,
  two 16 MiB flows with a 6.7 ms start offset on a shared 10 Gb/s egress.
  Profile F setup uses `config/{profile_f_topology,profile_f_scenario,profile_f_hotspot}.txt`.
- **Layout and statistics.** Small paired throughput insets for DCQCN and
  Symphony on common axes, time since first start (ms) versus payload
  throughput (Gb/s) in 100 µs bins, plus an eight-rank, two-spine schematic
  showing the pinned hotspot, delayed rank, and CE consumers. No interval
  for one flow pair per treatment.
- **Finding and limit.** Lagging FCT fell **21.424 → 15.555 ms**, while leading
  FCT rose **21.424 → 38.436 ms**. Time from first start until both completed
  rose **28.124 → 38.436 ms**. This validates the direction of the
  progress-based response and exposes a completion-time tradeoff. The
  two-flow microbenchmark uses fixed alpha and has no collective CCT.
- **Reuse.** Crop or reduce `mix/output/symphony_two_flow/throughput.pdf`
  and pair it with a simplified Profile F schematic.

### 2 · Original hypothesis — does separating feedback help?

- **Question.** Can Symphony-only CE change a ConWeave forwarding decision,
  and does suppressing that feedback improve CCT?
- **Sources and coverage.** M `per-run.csv`; P
  `analysis/figures/profile-f-five-treatment/{pilot-summary,symphony-exclusion-decisions}.csv`.
  Compare original shared/separated combinations at 512 KiB, 1, 2 and
  4 MiB, all four scenarios, seeds 1–10. The trace callout uses the four
  512 KiB seed-1 original shared-CE pilot scenarios.
- **Layout and statistics.** Left, 2×2 scenario grid, chunk size on x and
  CCT gain from separation (%) on y, with paired medians, pointwise 95%
  intervals and a zero line. Right, descriptive NOTIFY counts by cause
  and the number of confirmed forwarding changes, with no interval.
- **Finding and limit.** At 512 KiB, separation won **20/40** original
  comparisons and every scenario interval included zero. At 4 MiB,
  median original-combination effects ranged from **−1.87%** in hotspot to
  **+0.72%** in skew-only. In the pilot, **631 of 1,001** NOTIFYs were
  Symphony-only. **Nine** actual reroutes followed exclusion of the first
  sampled candidate by Symphony-only feedback. The traced decisions
  establish that the signal can affect routing. Their counterfactual
  CCT effect is unknown. DCQCN still sees both mark causes under separation.
- **Reuse.** Adapt `results/profile-f/paired-cct-effects.pdf` for the
  512 KiB result. The multi-size comparison and provenance inset need a
  combined slide. Final local-alpha feedback comparisons appear in figure 6.

### 3 · Design motivation — same-egress competition and alpha windows

- **Question.** How often were earlier-step packets queued where Symphony
  marked, and can the switch-wide adaptation population continue driving
  alpha upward when a local gate already blocks most selected marks?
- **Sources and coverage.** Exact queue snapshots in
  `analysis/figures/profile-f-4mib-clean-seed2-mark-queues.csv` for both
  original combined feedback policies, 4 MiB clean, seed 2. Alpha windows in
  `analysis/figures/profile-f-egress-alpha-experiment/{alpha-windows,per-run}.csv`
  for 4 MiB hotspot, seeds 1 and 3, shared CE, egress gate held fixed,
  comparing switch-wide adaptation with the temporary local-alpha build.
- **Layout and statistics.** Panel A shows the fraction of actual marks
  with zero versus any strictly earlier same-job packets queued on the
  same egress, with raw event counts and queued-byte examples. Panels B
  and C show the two hotspot seeds. Plot simulation time (ms) versus
  peak ToR alpha across ToRs per 100 µs window; add an aligned strip or
  callout for the share of window packets counted as outpacing. Keep
  these selected traces descriptive, with no seed-level interval.
- **Finding and limit.** In the clean snapshot the queue held no earlier
  step at **1,010/1,123 shared marks (89.9%)** and
  **1,097/1,229 separated marks (89.3%)**. In the hotspot probe, the
  switch-wide gate passed **1,610 of 224,866** selected packets in seed 1.
  Local adaptation changed peak ToR alpha **420 → 16** and marks
  **1,610 → 350**. In seed 3, peaks changed **98 → 25** and marks
  **640 → 368**, while CCT moved only **136.19 → 135.77 ms** compared
  with **173.88 → 133.19 ms** in seed 1. This motivates gating marks on
  earlier queued traffic and counting only locally eligible outpacing
  packets in the numerator while keeping all observed collective packets
  in the denominator. A queue snapshot cannot establish sender readiness
  or future competition. The temporary probe is mechanism evidence.
- **Reuse.** Adapt `analysis/figures/profile-f-egress-alpha-experiment/timeline.pdf`
  and the queue CSV; retain both hotspot seeds to show effect variability.

### 4 · Four-stage CCT ablation under ConWeave

- **Question.** What does each successive change contribute when the
  feedback policy stays fixed?
- **Sources and coverage.** M `results/profile-f-all-treatments-10seeds/per-run.csv`
  and `paired-cct.csv`. Within each policy compare standalone ConWeave →
  original Symphony combination → egress-gated combination with switch-wide
  alpha → egress-gated combination with local alpha. All four scenarios,
  sizes, and seeds. Reuse one standalone baseline in each policy panel.
- **Layout and statistics.** Two policy rows by four scenario columns.
  Each facet shows three successive paired contrasts with x = chunk size
  and y = CCT gain over the preceding stage (%). Use paired medians and
  pointwise 95% intervals. Stage one adds original Symphony with the
  panel's policy; the next two contrasts hold that policy fixed.
- **Finding and limit.** At 4 MiB original shared and separated combinations
  each won **0/40** against ConWeave. Egress gating improved on the same-policy
  original in **39/40 shared** and **35/40 separated** comparisons. Local
  alpha improved on same-policy gating in **39/40** and **40/40**.
  Across 2 and 4 MiB, local alpha won **156/160**, with pointwise
  scenario-level median gains of **8.7–24.7%**. At 512 KiB the alpha step
  won **29/40 and 25/40**, so the large-chunk result has limited reach.
  Successive percentage gains have different denominators and must not
  be added.
- **Reuse.** Modify `results/profile-f-all-treatments-10seeds/paired-cct.pdf`.
  It already has the alpha contrast; compute the first two contrasts from
  the per-run CCTs using the same method.

### 5 · Six mechanism metrics for local adaptation

- **Question.** What changes in switch state, collective overlap, and
  fabric service accompany the adaptation gain?
- **Sources and coverage.** M `per-run.csv`; raw `collective.log`,
  `rates.csv`, and `ports.csv` if verifying definitions. Main plot:
  2 MiB across all four scenarios and seeds 1–10. Compare the four
  egress-aware ConWeave combinations, with versus without local alpha,
  matched on feedback policy. The ablation still shows all sizes.
- **Layout and statistics.** Six small multiples in a 2×3 grid. X is
  scenario, colors mark feedback policy, and the y-axis is local minus
  switch-wide for each metric: peak ToR alpha (unitless), mean active
  logical steps (time-weighted count), Symphony marks (events), DCQCN
  rate cuts (events), sampled sender pacing (Gb/s), and collective-data
  fabric utilization (percentage points). Use median paired deltas and
  95% seed-bootstrap intervals within each scenario and policy.
- **Finding and limit.** Descriptive paired medians across 40 observations
  per policy were **−275/−234** peak alpha, **−0.085/−0.042** mean
  active steps, **−548.5/−509.5** marks, **−435/−390.5** cuts,
  **+1.21/+1.07 Gb/s** pacing, and **+13.59/+13.17 points** utilization
  (shared/separated). The relatively small overlap delta helps explain
  why lower mark counts need not correspond to a large loss of alignment.
  Packet-weighted pacing is sampled rate setting, and full-run utilization
  includes CCT in its denominator. These measurements cannot assign a
  causal share of the CCT gain to one counter. Full-size signed effects
  and scenarios with weaker responses remain in the appendix.
- **Reuse.** Replace the dense `results/profile-f-all-treatments-10seeds/mechanisms.pdf`
  slide with the focused paired grid; reuse its source data and definitions.

### 6 · Final combinations versus standalone ConWeave

- **Question.** Is the final design faster than standalone ConWeave, and
  does shared versus separated feedback change that conclusion?
- **Sources and coverage.** M `{per-run,paired-cct,paired-summary}.csv`
  under `results/profile-f-all-treatments-10seeds/`. Standalone ConWeave
  and both final local-alpha combinations, all four sizes/scenarios,
  seeds 1–10.
- **Layout and statistics.** Left, 2×2 scenario CCT scaling panels with
  only these three curves (median ms versus chunk size). Right, a compact
  paired-effect view by chunk/scenario: each local-alpha policy against
  ConWeave, with paired medians and 95% intervals. If space permits, add
  a row of direct separated-vs-shared effects rather than inferring the
  contrast from two marginal intervals.
- **Finding and limit.** At 4 MiB both variants won **32/40** against
  ConWeave and **10/10** each in hotspot, but only **5/10 shared** and
  **3/10 separated** in skew-only. Median hotspot CCT was **142.34 ms**
  for ConWeave and **133.79/134.47 ms** for the combinations. In skew-only
  it was **126.59 ms** versus **127.89/129.25 ms**. Across all sizes,
  separation won **68/160** direct comparisons. Its 4 MiB paired effect
  was **−2.06%** in skew-only (95% interval **−5.73 to −0.09%**) and
  **+2.25%** with both perturbations (interval **−0.11 to +6.12%**).
  The design improves performance in many cells while leaving regions
  where standalone ConWeave is competitive. Show all cells.
- **Reuse.** Extract the three CCT curves from the overall graph and
  the relevant contrasts from `paired-cct.pdf`. Keep the ten-treatment
  plot as the comprehensive appendix reference.

### 7 · Modified Symphony under ECMP

- **Question.** Does the modified package help even without ConWeave?
- **Sources and coverage.** M+E joined `per-seed-cct.csv`. ECMP + local-alpha
  Symphony versus ECMP + original Symphony and ECMP + DCQCN. All four
  sizes/scenarios, seeds 1–10.
- **Layout and statistics.** Two panels by ECMP baseline, x = chunk size,
  y = paired CCT gain (%), with one series per scenario, median effects,
  paired 95% intervals and a zero reference.
- **Finding and limit.** Against original Symphony it won
  **39/40, 40/40, 40/40 and 40/40** from 512 KiB to 4 MiB. At 4 MiB the
  clean/hotspot/skew/both gains were **16.70%, 13.66%, 15.98%, 14.10%**.
  The 4 MiB hotspot interval was **11.45–16.22%**. Against ECMP + DCQCN
  it won **36/40** at 4 MiB, with gains of **3.35–10.52%** by scenario.
  The benefit extends to ECMP. This comparison changes both gating and
  adaptation, and E was collected as a separate matched batch.
- **Reuse.** Plan a new paired view from the saved join; the comprehensive
  CCT plot already shows absolute times.

### 8 · Independent workload sensitivity

- **Question.** Does the relative performance change when either rank
  delay or background volume is increased while other settings stay fixed?
- **Sources and coverage.** **Delay:** M 250 µs controls and D
  `summary.csv`, skew-only and hotspot + skew. Compare 500 µs at 1 MiB
  and 1,000 µs at 2 MiB (seeds 1–3), and 2,000 µs at 4 MiB (seeds 1–10).
  Background stays at 8 MiB per flow wherever enabled. **Volume:** M 8 MiB
  controls and V `summary.csv`, 4 MiB hotspot-only, 4/8/16 MiB per flow,
  no rank skew, seeds 1–10. Both sweeps use ConWeave and both final
  local-alpha variants.
- **Layout and statistics.** Left, two scenario facets for delay, with
  chunk and delay pair on x and within-seed short-to-long CCT change (ms)
  on y. Show per-seed points and medians, and paired 95% intervals for
  the ten-seed cells only. Right, background volume per flow (MiB) on x
  and paired CCT gain (%) versus ConWeave on y, with both policies and
  95% intervals.
- **Finding and limit.** At 4 MiB, ConWeave's median delay change was
  **+6.37 ms** in skew-only (0/10 faster) and **−6.93 ms** with both
  (6/10 faster). In the joint scenario, shared/separated changed by
  **+0.50/+3.53 ms**. At 4/8/16 MiB per flow, shared gains were
  **6.85%/7.50%/3.32%** and separated gains
  **8.15%/5.73%/5.06%**. The benefit can shrink with heavier traffic;
  the feedback ranking is variable. The delay pairs differ by size,
  and increased volume changes background duration as well as bytes.
- **Reuse.** Expand the three-seed
  `analysis/figures/profile-f-scaled-skew/paired-cct.pdf` with the
  ten-seed data and plot delay changes directly. Extend the background
  table in `analysis/figures/profile-f-background-volume/` with 8 MiB.

## Appendix figures

| Figure and question | Exact sources and coverage | Layout, statistics, results and limits |
| --- | --- | --- |
| **A1. What are the absolute CCTs across all treatments?** | M+E `analysis/figures/profile-f-overall-cct/{median-cct,per-seed-cct}.csv`; ten treatments, four sizes/scenarios, ten seeds. | Reuse `overall-cct.pdf`, median CCT (ms) vs chunk in four scenario panels, with quartiles available in CSV. At 4 MiB hotspot, ECMP + original/modified Symphony measured **199.72/171.49 ms**. Medians are descriptive and do not quantify paired uncertainty. |
| **A2. Does background volume change the delay effect?** | M+D+X `analysis/figures/profile-f-crossed-4MiB/{per-run,paired-cct,contrasts}.csv`; 4 MiB, both perturbations, three treatments, seeds 1–10, crossing 8/16 MiB per flow with 250/2,000 µs. | Reuse `delay-by-background.pdf` (volume on x, within-seed delay effect in ms on y); add the median seed-wise interaction and existing 95% intervals. ConWeave **+3.45 ms** (interval **−10.15 to +20.99**), shared **+0.91 ms**, separated **−0.08 ms**. All intervals include zero. |
| **A3. Do the mechanism patterns persist across sizes?** | M `results/profile-f-all-treatments-10seeds/per-run.csv`; standalone ConWeave and four egress-aware variants, all sizes/scenarios, ten seeds. | Reuse `mechanisms.pdf` with chunk on x, scenario facets and per-run metric medians; use paired intervals if adding contrast panels. At 4 MiB median last-CNP-to-ACK fell by **2.65/3.06 ms** with local alpha. This is an elapsed time including useful transmission; ordinary marks and reroutes generally increased. |
| **A4. Do VOQ flushes preserve modeled delivery?** | P `analysis/figures/profile-f-ordering/{affected-runs,packet-timelines,timer-flushes}.csv`; original 512 KiB hotspot-bearing ConWeave cases, seeds 1–10 and five selected probe replays. | Make a selected timeline, time (µs from expiry) vs byte offset or event lane, with no interval. Original results contain **42 notifications and 15 flushes in 14 runs**; replays verified **570 QPs**. Detailed byte verification does not cover every larger-chunk case. |
| **A5. How did the standalone Figure 4 reproduction differ?** | `mix/output/symphony_figure4/dedicated-rails/bytes-8000000/{figure4a_points,collectives}.csv`; seed 1, DCQCN vs adaptive Symphony, four flat 32-rank rings, 8,000,000 B chunks. | Reuse `figure4a.pdf`, active steps vs time (ms). Peaks **14 → 3** and CCT **4.399 → 5.531 s**. One pair, no interval. Fabric and workload differ from Profile F and the published workload. |
