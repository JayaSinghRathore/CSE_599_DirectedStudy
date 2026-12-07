# Implementation and delivery validation

These results support correctness and standalone behavior. Some fixture
CCTs duplicate primary cases. No fixture, probe, or historical
reproduction adds an observation to the primary manifest.

| Curated files | Original source and scope |
| --- | --- |
| `fixtures/` | Matching directory names under `analysis/figures/`, using each source's `summary.csv`. Seed-1 Profile F standalone, integration and provenance fixtures, including quiet/unloaded controls. See the [fixture index](../../../docs/experiment-artifacts.md) and [validation report](../../../docs/profile-f-validation.md) for topology, sizes, scenario setup and trace-backed regression commands. |
| `original-sweep/` | `analysis/figures/profile-f-seeds-1-10/{run-summary.csv,run-inputs.sha256}`. 200 completed cases, five treatments, 512 KiB, four scenarios, seeds 1–10. Keeps the archived executable/library/input hashes. The original source revision is unknown. Archived absolute binary paths may no longer resolve. |
| `ordering/` | `analysis/figures/profile-f-ordering/`. Original 512 KiB hotspot-bearing ConWeave cases, with 14 affected runs, 42 notifications and 15 timer flushes; five probe replays audited 570 QPs. Retains timeline, byte-accounting and affected-packet CSVs. Replay metadata is documented in the [ordering audit](../../../docs/profile-f-ordering-audit.md). These probes do not verify all larger primary runs. Synthetic payload lengths test contiguous byte delivery and ACK accounting; reduction arithmetic is outside the model. |
| `two-flow/` | `mix/output/symphony_two_flow/`. Seed 1, one shared 10 Gb/s egress, two 16 MiB flows with 6.7 ms start offset, DCQCN vs original Symphony with fixed alpha and gain 0.01. Raw FCT/scenario files and 100 µs throughput CSVs support the standalone presentation panel. Exact revision is unknown. |
| `figure4/` | `mix/output/symphony_figure4/dedicated-rails/bytes-8000000/`. Seed 1 off/on, four flat 32-rank rings, dedicated 10 Gb/s NICs, 8,000,000 B chunks. Copies the original plot points, CCT and effective configs for the historical appendix. `research-build-identifiers.txt` is from `analysis/figures/symphony-figure4/` and identifies that research bundle's binary/library rather than establishing the container build identity. |

See the [dataset inventory](../../../docs/evaluation-datasets.md) for the
remaining historical experiments. The original trace files remain in place.
