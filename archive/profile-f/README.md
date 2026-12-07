# Temporary local-alpha experiment

`build_profile_f_egress_alpha_experiment.py` is the original prototype.
It patched the pre-integration switch source and logged the original and
same-egress numerator side by side. The script requires the source snapshot
with egress-aware mode 3 and the original switch-wide alpha counter update.
From the repository root of that snapshot, with `analysis/` on the Python
module path, it takes `--base-build`, optional `--headers`, and `--output`.

For the same behavior in the integrated simulator, use
`conweave-symphony-egress-alpha`. The integrated seed-1 and seed-3 4 MiB
hotspot replays reproduced the prototype's shared-CE CCTs, alpha windows,
and telemetry CSVs. The original prototype's dual-numerator audit and
figures are stored in `analysis/figures/profile-f-egress-alpha-experiment/`
in the research workspace. [Integrated selector and workload](../../docs/profile-f.md#egress-aware-alpha-experiments)
