# Profile F analysis tools

Run the commands from the simulator repository root, the directory
containing `waf` and `config/`. Python module names mirror the paths under
`analysis/`.

| Path | Role |
| --- | --- |
| `run_profile_f.py` | Runs a chunk-and-seed batch, validates the collective, and writes run status and telemetry. |
| `plot_profile_f_matrix.py` | Reads the complete four-size, nine-treatment matrix and produces CCT, mechanism, and runtime figures. |
| `common/` | Shared log parsing, trace compaction, sender recovery metrics, paired statistics, paths, and ring timing. |
| `diagnostics/` | Packet-level ordering and egress queue probes and the ordering analyzer. |
| `tests/` | Regression tests for workload configuration, packet feedback, and historical generators. |
| `historical/` | Reproduction tools for earlier experiments, grouped by workload. |

```bash
python3 -m analysis.run_profile_f --help
python3 -m analysis.plot_profile_f_matrix SWEEP_ROOT FIGURE_DIR
python3 -m unittest discover -s analysis/tests -v
```

The runner includes original Symphony, egress-aware marking, and local
alpha adaptation with shared CE and separated feedback.
[Workload and selectors](../docs/profile-f.md) ·
[Trace-backed test fixtures](../docs/experiment-artifacts.md#trace-backed-tests)

## Historical workflows

- `historical/profile_f/` holds the seed-1 pilot analyzer and the earlier
  200-run, five-treatment sweep analyzer. [Reproduction recipe](../docs/profile-f-seeds-1-10.md#reproduction)
- `historical/ring/` holds the standalone ring suite and its log analyzer and
  plotting helper. [Validation commands](../docs/ring-validation.md)
- `historical/symphony/` holds the standalone two-flow validation, Figure 4
  reconstruction, workload and scope diagnostics, and paper comparison tools.
  [Historical Symphony commands](../docs/historical-symphony.md)
- `historical/conweave/` holds the original flow-level plotters.
  [Historical ConWeave commands](../docs/historical-conweave.md)

When a historical command writes into its input directory, replot a copy to
retain the original artifacts. The temporary local-alpha builder and its
original source requirements are documented in the archive.
[Archived experiment](../archive/profile-f/README.md)
