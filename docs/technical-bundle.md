# Profile F technical bundle

Verified state of the ConWeave + Symphony Profile F evaluation as of
2026-11-29, `main` at `0c96e47`. Baseline (512 KiB, five treatments) and new
chunk-size results are kept in separate sections. Task-sheet IDs are given in
brackets.

## Commits

| Item | Commit | Note |
| --- | --- | --- |
| Simulator code used for checks, smoke test and traces | `f3c17ff` | Fresh clone, Docker image `conweave-symphony` (A1) |
| Simulator code change since then | none | `ea44ecb` and `dda0bcf` change docs, `test.py` mode and analysis scripts only; the image stays valid |
| 512 KiB baseline results | committed in `3314386` | `results/profile-f/`; build and input hashes are in the local `run-inputs.sha256`, not in the repo |
| Chunk-size sweep results (512 KiB–4 MiB, nine treatments) | committed in `5c3df35` | `results/profile-f-all-treatments-10seeds/`; the code commit that produced them is not recorded (open concern 1) |
| Verification scripts and labeled figure | `dda0bcf` (PR #2) | `analysis/check_profile_f_512k.py`, `analysis/plot_profile_f_512k_paired.py` |

## Environment and setup [A1–A3, A7]

Apple Silicon Mac, Docker through Colima (4 CPU, 5.8 GB), image from the repo
`Dockerfile` (Ubuntu 20.04, Python 2.7.18, Python 3.8.10, Matplotlib 3.7.5).

```sh
git clone https://github.com/OwenSchillaci/Conweave-Symphony.git
cd Conweave-Symphony
git rev-parse HEAD                       # record before building; the image has no .git
docker build -t conweave-symphony .      # waf build ~1 m 41 s
mkdir -p mix/output
docker run --rm -it --user "$(id -u):$(id -g)" \
    -v "$PWD/mix/output:/simulator/mix/output" conweave-symphony bash
```

| Check | Command (in the container unless noted) | Result |
| --- | --- | --- |
| Smoke test [A2] | `python3 -m analysis.run_profile_f --build build --output "$out/smoke" --seed 1 --chunk 16384 --scenarios clean --treatments dcqcn symphony conweave conweave-symphony conweave-symphony-separated` | 5/5 completed, 112 transfers each; CCT 0.649–0.674 ms |
| Python tests [A3] | `python3 -m unittest discover -s analysis/tests -v` | 16 tests: 8 pass, 0 fail, 8 skip (fixtures in `analysis/figures/` not in the repo) |
| C++ tests [A3] | root container; `CXXFLAGS_EXTRA="-fpermissive" ./waf configure --build-profile=optimized --disable-python --enable-tests && ./waf build && python test.py -s devices-point-to-point` | `devices-point-to-point` passes all 6 cases, including shared and separated ConWeave |
| Baseline data check [B1–B3] | `python3 -m analysis.check_profile_f_512k` (host or container) | 200/200 runs, 0 missing or duplicate; 280 paired % and 28 summaries match |

## Baseline: 512 KiB, five treatments, seeds 1–10 [B1–B4]

Source: `results/profile-f/`. 200 runs = 4 scenarios × 5 treatments × 10
seeds. Median CCT (ms):

| Scenario | ECMP + DCQCN | ECMP + Symphony | ConWeave | Shared CE | Separated |
| --- | --- | --- | --- | --- | --- |
| Clean | 22.27 | 22.68 | 17.33 | 17.41 | 17.44 |
| Hotspot | 27.73 | 32.45 | 21.41 | 22.02 | 21.65 |
| Skew | 24.06 | 22.29 | 16.72 | 17.69 | 17.91 |
| Both | 28.23 | 32.76 | 20.87 | 21.84 | 21.69 |

Paired improvement % = 100 × (reference CCT − tested CCT) / reference CCT,
same scenario and seed; positive = tested faster. Median, [95% bootstrap
interval], wins/10:

| Scenario | Shared vs ConWeave | Separated vs ConWeave | Separated vs shared |
| --- | --- | --- | --- |
| Clean | +0.49 [−3.60, +6.28], 6 | +0.16 [−3.05, +5.67], 5 | +0.60 [−2.73, +2.96], 6 |
| Hotspot | −1.88 [−6.09, +3.32], 3 | −1.99 [−9.56, +3.53], 4 | +0.19 [−5.17, +1.94], 6 |
| Skew | −5.58 [−9.79, −0.43], 2 | −8.96 [−12.10, −0.86], 1 | −0.33 [−4.99, +0.71], 3 |
| Both | −5.87 [−10.28, +0.19], 3 | −3.48 [−9.40, +1.59], 3 | −0.10 [−2.19, +4.39], 5 |

Both combinations beat both ECMP baselines in all 40 pairs (median 20–33%).
Neither consistently beats ConWeave; in skew, ConWeave is faster in 8 and 9
of 10 seeds. Separated beats shared CE in 20 of 40 pairs. Full table:
`results/profile-f/paired-cct-table.md`; figure:
`results/profile-f/paired-cct-effects-labeled.pdf`.

## New results: chunk sizes 512 KiB–4 MiB, nine treatments, seeds 1–10 [N2–N4, N6]

Source: `results/profile-f-all-treatments-10seeds/` (`per-run.csv`,
`results.md`). 1,440 runs = 4 sizes × 4 scenarios × 9 treatments × 10 seeds.
The 200 baseline-treatment runs at 512 KiB in this sweep reproduce
`results/profile-f/run-summary.csv` exactly (largest CCT difference 0.0 ms).

Median CCT (ms), five original treatments:

| Chunk | Scenario | ECMP + DCQCN | ECMP + Symphony | ConWeave | Shared CE | Separated |
| --- | --- | --- | --- | --- | --- | --- |
| 1 MiB | Clean | 46.77 | 49.52 | 33.97 | 34.96 | 35.30 |
| 1 MiB | Hotspot | 54.06 | 68.17 | 40.70 | 49.47 | 40.95 |
| 1 MiB | Skew | 46.08 | 47.56 | 33.33 | 34.31 | 35.13 |
| 1 MiB | Both | 54.31 | 72.06 | 40.44 | 40.91 | 42.45 |
| 2 MiB | Clean | 93.38 | 113.63 | 68.05 | 104.53 | 104.96 |
| 2 MiB | Hotspot | 101.58 | 120.52 | 75.22 | 109.46 | 107.75 |
| 2 MiB | Skew | 90.72 | 111.59 | 71.88 | 101.05 | 93.39 |
| 2 MiB | Both | 100.16 | 116.30 | 74.30 | 112.96 | 103.96 |
| 4 MiB | Clean | 175.22 | 200.94 | 132.75 | 168.32 | 167.96 |
| 4 MiB | Hotspot | 181.91 | 199.72 | 142.34 | 169.91 | 171.22 |
| 4 MiB | Skew | 186.96 | 201.89 | 126.59 | 166.05 | 167.39 |
| 4 MiB | Both | 178.10 | 201.19 | 140.64 | 170.69 | 173.08 |

Paired median % and wins/10 (recomputed from `per-run.csv`):

| Chunk | Comparison | Clean | Hotspot | Skew | Both |
| --- | --- | --- | --- | --- | --- |
| 1 MiB | Shared vs ConWeave | −2.64, 3 | −11.89, 5 | −3.67, 2 | −4.34, 4 |
| 1 MiB | Separated vs shared | −1.87, 4 | +1.43, 6 | −2.07, 3 | −0.08, 5 |
| 2 MiB | Shared vs ConWeave | −41.56, 0 | −45.19, 0 | −37.20, 0 | −49.91, 1 |
| 2 MiB | Separated vs shared | −1.87, 4 | +2.55, 7 | +4.23, 6 | +1.31, 5 |
| 4 MiB | Shared vs ConWeave | −27.16, 0 | −18.01, 0 | −29.99, 0 | −21.98, 0 |
| 4 MiB | Separated vs shared | −1.36, 5 | −1.87, 4 | +0.72, 6 | +0.26, 6 |

Separated beats shared CE in 20, 18, 22 and 21 of 40 pairs at 512 KiB, 1 MiB,
2 MiB and 4 MiB. With original Symphony, both combinations fall well behind
ConWeave from 2 MiB. Egress-aware Symphony with local alpha beats ConWeave in
29–35 of 40 pairs per size (shared) and 28–34 (separated); its weak case is
4 MiB skew (5/10 and 3/10). See `results.md` for the local-alpha analysis.

**Chunk size and hotspot exposure.** The hotspot is a fixed 2 × 8 MiB of
background traffic starting at 9.95 ms. In the traced 512 KiB `both` shared-CE
run it finished at 32.68 and 32.76 ms, so it overlapped the whole 21.2 ms
collective. At 2–4 MiB the collective runs 70–200 ms; if the hotspot ends at a
similar time, it overlaps only the first part of the collective. This is an
estimate: per-run background completion times are not in `per-run.csv`.

## Delivery and incomplete runs [C3, N5]

| Set | Runs | Timed out or failed | Runs with gap NACKs (total) |
| --- | --- | --- | --- |
| 512 KiB baseline | 200 | 0 | 14 (42); 15 VOQ timer flushes |
| Sweep, five original treatments, 1 MiB / 2 MiB / 4 MiB | 200 each | 0 | 10 (29) / 5 (13) / 8 (16) |
| Sweep, all nine treatments | 1,440 | 0 | 59 cases (163), per `results.md` |

Runs with gaps are kept. The ordering audit (`docs/profile-f-ordering-audit.md`)
shows the gaps come from early VOQ timer flushes (16 µs margin too small for
the 10 Gb/s hotspot), occur with standalone ConWeave too, and are repaired by
NACK, rewind and retransmission; delivery was verified packet by packet in
five 512 KiB replays. The sweep sizes were not replay-audited.

## Packet evidence [A4, L2, C1, C2, C4]

From a traced run on `f3c17ff` (deterministic; outputs are not committed):

```sh
python3 -m analysis.run_profile_f --build build --output "$out/run" --seed 1 \
    --chunk 524288 --scenarios both \
    --treatments conweave-symphony conweave-symphony-separated \
    --mark-provenance --pilot-detail --no-plots
```

CCT: shared 21.247 ms, separated 21.388 ms.

| Evidence | IDs and times | Result |
| --- | --- | --- |
| Shared vs separated NOTIFY [A4] | Symphony-only CE at ToR 13: shared 132 → 132 NOTIFYs; separated 218 → 0. Queue-only 122/118 and dual 1/2 NOTIFY in both | Separation suppresses only Symphony-only NOTIFYs |
| Same packet in both runs [A4] | data_uid 14355 marked Symphony-only at ToR 12, 11.128920 ms | NOTIFY 14615 in shared only; CNP feedback in both |
| NOTIFY without reroute [L2] | 14615 refreshed by 14750 (Symphony-only) on path 520; flows 0, 28, 56 time out at 11.175–11.185 ms with both paths blocked | `found=0`, `changed=0` |
| Reroute caused by a Symphony-only mark [C1] | data 195947 (flow 68) marked 27.861033 ms → NOTIFY 196425 → path 520 blocked 27.867934 ms → decision 196611 at 27.884230 ms moves flow 12 520 → 519 → `CW_PROV_TX` data 196681 at 27.909225 ms | Of 29 decisions with the first candidate excluded and the second free: 21 queue-caused (19 moved), 8 Symphony-only (1 moved); 83 of 301 decisions changed path |
| Path load at that decision [C2] | `ports.csv`, 27.7–27.8 ms bin | Both ToR 12 uplinks ~100%; spine 14 (new) mean queue 55.4 KB, 4 RED marks, hotspot active; spine 15 (blocked) 42.9 KB, 0 RED, rising |
| Reordering after the switch [C3, C4] | packet 196681 held 12.4 µs in the ToR 13 VOQ, released by TAIL at 27.925313 ms | No timer flush, no gap |

The trace shows the mechanism; it does not establish a CCT benefit or penalty.

## Open concerns

1. The code commit that produced the chunk-size sweep is not recorded; the
   sweep includes the egress-aware and local-alpha code from `9ecaea3`.
   Record the evaluated commit and input hashes next to `per-run.csv`.
2. Eight Python tests skip because the trace fixtures in `analysis/figures/`
   are not in the repository.
3. The VOQ timer margin (16 µs) produces early flushes under the hotspot; a
   matched margin-sensitivity run across ConWeave treatments is recommended
   before claiming small CCT differences.
4. Results for O1 (proportional rank delay) and O2 (background volume) are
   marked done on the task sheet but are not in the repository.
5. N6 notes that the 2 MiB replication should be repeated with the variable
   delay and local-alpha Symphony.
6. Packet-level evidence comes from one seed at 512 KiB; hotspot exposure at
   larger chunks is estimated, not measured.
7. The task sheet still points to `ns-3.19/src/point-to-point/model/`; the
   code is at `src/point-to-point/model/`. T5 lists T2, which is not on the
   current sheet.
