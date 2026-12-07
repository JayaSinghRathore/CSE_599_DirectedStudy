# Redesigned evaluation figures

Compare with the [original gallery](../figures/README.md). The redesign uses
the same curated data, matched seeds, and pointwise 95% bootstrap intervals.
Bars and CCT scaling lines show absolute medians. The paired panels retain
uncertainty, and the delay and crossed plots show seed-level variation.

Gray denotes standalone routing, amber original Symphony, purple egress
gating with switch-wide adaptation, and teal egress gating with local alpha.
Dashed lines, square markers, or hatching distinguish separated feedback
where both policies appear together. The diagnostic panels use colors for
the observed event types and label the run selection explicitly.

From the simulator root:

```bash
python3 -m analysis.plot_final_evaluation_redesign
```

## Main figures

- Standalone validation and Profile F · [PDF](main/01-standalone-validation.pdf) · [PNG](main/01-standalone-validation.png)
- Feedback separation CCT · [PDF](main/02a-feedback-cct.pdf) · [PNG](main/02a-feedback-cct.png)
- NOTIFY and forwarding evidence · [PDF](main/02b-notify-and-forwarding.pdf) · [PNG](main/02b-notify-and-forwarding.png)
- Mark-time queue occupancy · [PDF](main/03a-marking-scope.pdf) · [PNG](main/03a-marking-scope.png)
- Alpha adaptation time series · [PDF](main/03b-alpha-adaptation.pdf) · [PNG](main/03b-alpha-adaptation.png)
- Absolute ConWeave ablation at 4 MiB · [PDF](main/04-conweave-ablation-4MiB.pdf) · [PNG](main/04-conweave-ablation-4MiB.png)
- Alpha, marks, pacing, and utilization · [PDF](main/05a-mechanisms-marking-and-service.pdf) · [PNG](main/05a-mechanisms-marking-and-service.png)
- Step overlap and rate cuts · [PDF](main/05b-mechanisms-overlap-and-rate-cuts.pdf) · [PNG](main/05b-mechanisms-overlap-and-rate-cuts.png)
- Final combinations: absolute CCT · [PDF](main/06a-final-cct-scaling.pdf) · [PNG](main/06a-final-cct-scaling.png)
- Final combinations: paired gains · [PDF](main/06b-final-paired-cct.pdf) · [PNG](main/06b-final-paired-cct.png)
- Modified Symphony under ECMP · [PDF](main/07-modified-symphony-ecmp.pdf) · [PNG](main/07-modified-symphony-ecmp.png)
- Rank-delay sensitivity · [PDF](main/08a-rank-delay.pdf) · [PNG](main/08a-rank-delay.png)
- Background-volume sensitivity · [PDF](main/08b-background-volume.pdf) · [PNG](main/08b-background-volume.png)

## Supporting comparisons

- ablation absolute 1048576B · [PDF](support/ablation-absolute-1048576B.pdf) · [PNG](support/ablation-absolute-1048576B.png)
- ablation absolute 2097152B · [PDF](support/ablation-absolute-2097152B.pdf) · [PNG](support/ablation-absolute-2097152B.png)
- ablation absolute 524288B · [PDF](support/ablation-absolute-524288B.pdf) · [PNG](support/ablation-absolute-524288B.png)
- ablation paired separated · [PDF](support/ablation-paired-separated.pdf) · [PNG](support/ablation-paired-separated.png)
- ablation paired shared · [PDF](support/ablation-paired-shared.pdf) · [PNG](support/ablation-paired-shared.png)
- ecmp paired cct · [PDF](support/ecmp-paired-cct.pdf) · [PNG](support/ecmp-paired-cct.png)
- paired mechanism deltas · [PDF](support/paired-mechanism-deltas.pdf) · [PNG](support/paired-mechanism-deltas.png)

## Appendix

- A1 overall cct · [PDF](appendix/A1-overall-cct.pdf) · [PNG](appendix/A1-overall-cct.png)
- A2 crossed sensitivity · [PDF](appendix/A2-crossed-sensitivity.pdf) · [PNG](appendix/A2-crossed-sensitivity.png)
- A3 collective rate cuts · [PDF](appendix/A3-collective_rate_cuts.pdf) · [PNG](appendix/A3-collective_rate_cuts.png)
- A3 fabric data util pct · [PDF](appendix/A3-fabric_data_util_pct.pdf) · [PNG](appendix/A3-fabric_data_util_pct.png)
- A3 forwarded reroutes · [PDF](appendix/A3-forwarded_reroutes.pdf) · [PNG](appendix/A3-forwarded_reroutes.png)
- A3 mean steps · [PDF](appendix/A3-mean_steps.pdf) · [PNG](appendix/A3-mean_steps.png)
- A3 median last cnp to ack ms · [PDF](appendix/A3-median_last_cnp_to_ack_ms.pdf) · [PNG](appendix/A3-median_last_cnp_to_ack_ms.png)
- A3 peak tor alpha · [PDF](appendix/A3-peak_tor_alpha.pdf) · [PNG](appendix/A3-peak_tor_alpha.png)
- A3 queue marks · [PDF](appendix/A3-queue_marks.pdf) · [PNG](appendix/A3-queue_marks.png)
- A3 sender pacing gbps · [PDF](appendix/A3-sender_pacing_gbps.pdf) · [PNG](appendix/A3-sender_pacing_gbps.png)
- A3 symphony marks · [PDF](appendix/A3-symphony_marks.pdf) · [PNG](appendix/A3-symphony_marks.png)
- A4 voq delivery · [PDF](appendix/A4-voq-delivery.pdf) · [PNG](appendix/A4-voq-delivery.png)
- A5 historical figure4a · [PDF](appendix/A5-historical-figure4a.pdf) · [PNG](appendix/A5-historical-figure4a.png)
