# Final evaluation data

This bundle curates compact results from the original simulator outputs.
Paths named `mix/output/`, `analysis/figures/`, and `config/` are relative
to the ns-3.19 root. See the [dataset inventory](../../docs/evaluation-datasets.md)
and [approved figure plan](../../docs/evaluation-figures.md).
The rendered figures and regeneration command are in the [gallery](figures/README.md).
A lighter presentation version is available in the [redesigned gallery](figures-redesigned/README.md).

| Directory | New primary runs | Reused controls | Analysis use |
| --- | ---: | ---: | --- |
| [Main evaluation](main-evaluation/README.md) | 1,600 | 0 | Ten treatments across chunk size and scenario |
| [Rank delay](rank-delay/README.md) | 96 | 96 | Scaled versus fixed rank delay |
| [Background volume](background-volume/README.md) | 60 | 30 | Hotspot-only volume sweep |
| [Crossed sensitivity](crossed-sensitivity/README.md) | 60 | 60 | Delay-by-volume interaction |
| [Mechanism analysis](mechanism-analysis/README.md) | 0 | — | Selected queue, adaptation, and routing diagnostics |
| [Implementation validation](implementation-validation/README.md) | 0 | — | Regression fixtures, delivery audits, and standalone Symphony checks |

## Full run archive

`raw/mix/output/` and `raw/analysis/figures/` contain complete folder
copies of the five primary batches and the selected validation and
diagnostic runs. For archived sources, prepend `raw/` to the
repository-relative source paths below or in the manifest. The manifest's
original paths are retained for provenance. The raw archive includes
logs and can be distributed separately from the compact CSV bundle.

## Run identity and configuration

`manifest.csv` is the master index of **1,816 unique primary runs**, with
zero failed or missing cases in the listed designs. A `run_id` encodes
chunk bytes, scenario, treatment, seed, actual rank delay in µs, and
actual background MiB **per flow**, in that order. Disabled perturbations
are zero. Join a sensitivity directory's `reused-controls.csv` to
`manifest.csv` or the named source dataset's `runs.csv` by `run_id`.
A reused control belongs to its source dataset and can appear in multiple
analyses. Never pool it as another observation.

The manifest records the exact raw case path, effective config ID,
SHA-256 hashes of the original scenario and background manifest, wall time
and timeout in seconds, and validated transfer and dependency counts.
`effective-configs.json` stores the common setting blocks indexed by ID.
It omits run-specific output paths, seed, chunk size, delay vector, and
background path. Those dimensions are recorded in the manifest. The
background input remains in each raw scenario directory. `inputs/`
holds the topology, scenario template, and default hotspot manifest.

The run-status manifests and summaries agree on case identity and successful
completion. The existing runner's transfer validator checked all 112
transfers and 104 dependency releases against the saved ledgers for each
run, including exact tuple, payload, release time, and last-ACK CCT.
Sensitivity configs match their main-matrix controls apart from the
intended perturbations and run-specific paths. The ECMP extension matches
its original ECMP Symphony control apart from the intended Symphony
settings and run-specific paths. These checks verify completion and
scheduling, with packet-level delivery checks limited to the selected
replays in this bundle.

The exact source revision and simulator binary hash are **unknown** for
each primary batch. `9ecaea3` identifies the integrated ConWeave
local-alpha implementation in source history. It does not identify the
binary used for a saved run. Archived binary and input identifiers for
earlier runs are in [implementation validation](implementation-validation/README.md).
`checksums.sha256` verifies the curated file contents.

## Metrics and paired comparisons

`runs.csv` preserves the runner's compact summary fields. CCT, time
overlap, and dependency durations use nanoseconds. Peak and mean steps are
logical-step counts, with the mean time-weighted. Queue sizes are bytes.
Marks, NOTIFYs, reroutes, reply timeouts and buffered packets are counts.
See the main dataset's mechanism CSV for alpha, rates, utilization and CNP
tails. Missing telemetry fields stay unavailable. A zero event count
describes what the corresponding counter observed.

Follow the [figure plan](../../docs/evaluation-figures.md) for filters,
denominators and pointwise paired bootstrap intervals. The existing
`analysis.common.paired_metrics` functions can compute paired CCT gains
and their intervals from these compact rows. Use matched seeds within
each scenario, chunk, and perturbation setting. Preserve affected runs.
The raw archive preserves existing simulation logs. No new performance observations were added.
