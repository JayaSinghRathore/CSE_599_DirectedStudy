# Experiment reference

## Profile F validation
- [Profile F experiment inventory](profile-f-experiment-inventory.md) lists completed sweeps, reusable controls, and the crossed comparison.

- [Standalone checks](ring-validation.md) — quiet ConWeave, an ECMP ring, and Symphony's two-flow check.
- [Profile F validation and packet tracing](profile-f-validation.md) — standalone seed-1 results, shared-CE smoke tests, and a complete mark-to-reroute example.
- [Four-treatment pilot](profile-f-four-treatment-pilot.md) and [separated-feedback pilot](profile-f-separated-feedback.md) — seed-1 results that motivated the full sweep.
- [Ordering audit](profile-f-ordering-audit.md) — VOQ timer expirations, receiver sequence gaps, and transport recovery.
- [Saved runs and trace-backed tests](experiment-artifacts.md) — artifact locations and fixture commands.

## Historical reproduction

Run these commands as Python modules from the simulator repository root.
The implementations are grouped by experiment under `analysis/historical/`.
[Analysis directory guide](../analysis/README.md)


- [Symphony comparisons](historical-symphony.md) — paper comparisons and dedicated-rail Figure 4 commands.
- [Figure 4 reconstruction](symphony-figure4.txt), [workload and fabric study](figure4-workload-report.txt), and [egress-scope study](symphony-egress-scope.txt) — assumptions and results from those investigations.
- [Ring suite](historical-ring-suite.md) and [original ConWeave benchmarks](historical-conweave.md) — the 100 Gb/s occupancy suite and the flow benchmarks.
- [Archive index](../archive/README.md) — archived workload inputs and their original paths.
