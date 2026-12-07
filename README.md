# CSE 599 Directed Study: ConWeave and Symphony on an Asymmetric Fabric

Jaya Singh, University of Michigan, CSE 599 Section 179 (1 credit), Fall 2026

This repository is my directed study project. It extends our CSE 589
team project, [ConWeave + Symphony in ns-3.19](https://github.com/OwenSchillaci/Conweave-Symphony)
(Owen Schillaci, Jaya Singh and team). The simulator, the Profile F
workload, the five original treatments and the local-alpha Symphony
variants all come from that project. The CSE 599 work is the part listed
under [What I added](#what-i-added). The original project README is kept
as [README_CSE589.md](README_CSE589.md).

- [Proposal](docs/cse599/proposal.md)
- [Final report (PDF)](report/cse599-report.pdf) and [LaTeX source](report/)
- [Slides](slides/README.md)
- [Results, tables and figures](results/cse599/)

## Motivation

In CSE 589 every experiment used a symmetric leaf-spine fabric: two ToRs,
two spines and 10 Gb/s on every link. ConWeave picks between paths
without knowing their capacity, and a ring all-reduce waits for its
slowest transfer at every step. I wanted to know what happens when one
spine path is slower, which is common in practice (a degraded link, a
link running at a lower speed, mixed hardware). The questions are:

1. How much does a slower spine link hurt ECMP, ConWeave and the
   ConWeave + Symphony designs?
2. Does a capacity-aware version of ConWeave (CW-Cap) help?
3. Does the shared vs separated NOTIFY choice matter more when paths
   are not equal?
4. Which transfers become stragglers, and do they explain the CCT change?

## What I added

| Part | Files | What it does |
| --- | --- | --- |
| Asymmetric fabric | `analysis/run_profile_f.py` (`--asym-gbps`, `--asym-link`) | Copies the Profile F topology and lowers one ToR to spine link (default 13 to 15) to the given rate. RED thresholds stay the same at every rate, so only capacity changes. |
| CW-Cap | `src/point-to-point/model/conweave-routing.{h,cc}`, `scratch/network-load-balance.cc`, `scratch/profile-f.h` | Capacity-aware ConWeave. Turned on with `CONWEAVE_CAPACITY_AWARE 1`. |
| New treatments | `analysis/run_profile_f.py` | `conweave-cap`, `conweave-symphony-cap`, `conweave-symphony-separated-cap`, `conweave-symphony-egress-alpha-cap`, `conweave-symphony-egress-alpha-separated-cap` |
| Straggler tool | `analysis/straggler_analysis.py` | Finds the last transfer of each ring step, the time it held the step up, and how many of its bytes used the slow spine. |
| Sweep and analysis | `scripts/run_asym_sweep.sh`, `analysis/analyze_asym_sweep.py` | Runs the full experiment and builds the tables and figures. |
| Build without Waf | `tools/manual_build.py` | Builds the simulator with only g++ and Python 3 (no Python 2, Waf or Docker needed). |

### How CW-Cap works

At the source ToR, ConWeave chooses a new path when a flow starts, when
its flowlet expires, or when a reply times out. The original code samples
two paths uniformly at random and keeps the first one that has not been
excluded by a recent NOTIFY.

CW-Cap changes two things:

1. **Weighted sampling.** Each candidate is sampled with probability
   proportional to the path's bottleneck capacity. The capacity is the
   smaller rate of the two links on the path (ToR to spine and spine to
   ToR). It is computed once from the topology, the same way the code
   already builds the ConWeave routing table, so it plays the role of a
   control-plane input like in WCMP.
2. **Capacity tie-break.** If both candidates are usable and different,
   it keeps the one with more capacity.

If all paths to a destination ToR have the same capacity, CW-Cap calls the
original sampling code, with the same number of `rand()` calls. So on a
symmetric fabric CW-Cap gives exactly the same result as ConWeave. I
checked this for all four scenarios (the CCTs are equal to the
nanosecond). The simulator prints the number of decisions changed by the
tie-break as `PROFILE_F_CW_CAPACITY tie_breaks=N`.

### Straggler analysis

In a ring all-reduce a rank cannot start step k+1 until its predecessor's
step k transfer is acknowledged. For each of the 14 steps (7
reduce-scatter and 7 all-gather) the tool reports:

- the **straggler**, the transfer in that step that finished last,
- the **straggler gap**, its finish time minus the median finish time of
  the step (summed over all steps per run),
- the **slow share**, the fraction of a transfer's uplink bytes that went
  through spine 15 (the slow path), for the straggler and for the other
  transfers.

```sh
python3 -m analysis.straggler_analysis mix/output/<run>/<scenario>/<treatment>
```

## Build the simulator

Run all commands from the repository root.

**Option 1: Docker** (same as CSE 589)

```sh
git rev-parse HEAD
docker build -t conweave-symphony .
mkdir -p mix/output
docker run --rm -it --user "$(id -u):$(id -g)" \
    -v "$PWD/mix/output:/simulator/mix/output" conweave-symphony bash
```

**Option 2: without Docker** (Linux with g++ and Python 3.8 or newer)

```sh
python3 tools/manual_build.py -j 4
```

This reads each module's `wscript`, copies the headers to `build/ns3/`,
compiles the needed modules and links `build/scratch/network-load-balance`.
A full build takes about 15 minutes on two cores. Later builds only
recompile changed files. The analysis needs NumPy and Matplotlib.

**Check the build.** The smoke test should finish 112 transfers for each
treatment with CCT between 0.649 and 0.674 ms, the same as in CSE 589:

```sh
python3 -m analysis.run_profile_f --build build --output mix/output/smoke \
    --seed 1 --chunk 16384 --scenarios clean \
    --treatments dcqcn symphony conweave conweave-symphony conweave-symphony-separated
```

I also reran seed 2 at 512 KiB for seven treatments and four scenarios
with the no-Docker build. All 28 CCTs matched
`results/final-evaluation/main-evaluation/per-seed-cct.csv` exactly.

## Run the experiments

One asymmetric run (5 Gb/s slow link, all four scenarios):

```sh
python3 -m analysis.run_profile_f --build build --output mix/output/asym-5g \
    --seed 1 --chunk 524288 --asym-gbps 5 \
    --treatments conweave conweave-cap \
    --mark-provenance --pilot-detail --compact --no-plots
```

The full sweep: chunk sizes 512 KiB and 1 MiB, slow link at 10, 5 and
2.5 Gb/s, four scenarios, seeds 1 to 10. The CW-Cap treatments are not
run at 10 Gb/s because there they are identical to their base design.

```sh
scripts/run_asym_sweep.sh mix/output/asym-sweep 2
python3 -m analysis.analyze_asym_sweep mix/output/asym-sweep results/cse599
```

`SEEDS`, `CHUNKS` and `SPEEDS` can be set as environment variables to run
a smaller part. The script skips seeds that are already finished, so it
can be restarted.

## Treatments

| Name in runner | Short name | Routing | NOTIFY from Symphony-only marks | Capacity aware |
| --- | --- | --- | --- | --- |
| `dcqcn` | ECMP | ECMP | n/a | no |
| `conweave` | CW | ConWeave | n/a | no |
| `conweave-cap` | CW-Cap | ConWeave | n/a | yes |
| `conweave-symphony` | CW+Sym shared | ConWeave | yes | no |
| `conweave-symphony-separated` | CW+Sym sep | ConWeave | no | no |
| `conweave-symphony-separated-cap` | CW+Sym sep + Cap | ConWeave | no | yes |
| `conweave-symphony-egress-alpha` | CW+LA shared | ConWeave | yes | no |
| `conweave-symphony-egress-alpha-separated` | CW+LA sep | ConWeave | no | no |
| `conweave-symphony-egress-alpha-separated-cap` | CW+LA sep + Cap | ConWeave | no | yes |

"LA" is the local-alpha (egress-aware) Symphony from CSE 589, which was
the best combined design there.

## Results

All 1,920 runs completed (every run checked for 112 transfers and 104
dependency releases). The 480 runs at 10 Gb/s match the committed CSE 589
data exactly. Full tables are in [results/cse599](results/cse599/):
`runs.csv` (one row per run), `median-cct.csv` and `paired.csv`.
Paired gain = 100 x (reference CCT - tested CCT) / reference CCT, same
chunk, link speed, scenario and seed. Wins are out of 10 seeds per
scenario, so 40 per row below.

**1. Cost of asymmetry (512 KiB, clean, median CCT).**

| Design | 10 Gb/s | 5 Gb/s | 2.5 Gb/s |
| --- | ---: | ---: | ---: |
| ECMP | 22.3 ms | 31.0 ms | 57.0 ms |
| ConWeave | 17.3 ms | 21.6 ms | 25.4 ms |
| ConWeave share of bytes on the slow spine | 0.50 | 0.32 | 0.12 |

**2. CW-Cap has a crossover.** Paired wins over the base design, all four
scenarios together:

| Comparison | Chunk | 10 Gb/s | 5 Gb/s | 2.5 Gb/s |
| --- | --- | ---: | ---: | ---: |
| CW-Cap vs ConWeave | 512 KiB | identical | 8 / 40 | 31 / 40 |
| CW-Cap vs ConWeave | 1 MiB | identical | 3 / 40 | 24 / 40 |
| CW+LA sep + Cap vs ConWeave | 512 KiB | 31 / 40 | 17 / 40 | 36 / 40 |
| CW+LA sep + Cap vs ConWeave | 1 MiB | 28 / 40 | 12 / 40 | 32 / 40 |

At 512 KiB and 2.5 Gb/s, CW+LA sep + Cap is up to 12.0% faster than
ConWeave (hotspot, 10 of 10 seeds). At 5 Gb/s, CW-Cap is 5.7 to 11.9%
slower than ConWeave. One negative case: with the original Symphony,
Sym sep + Cap is slower than Sym sep in hotspot and both at 2.5 Gb/s.

**3. The straggler analysis explains the crossover** (512 KiB, clean).
At 5 Gb/s ConWeave already sends about the slow path's capacity share
(0.32 vs 1/3), and CW-Cap overloads the fast path: the straggler gap goes
from 15.9 to 19.0 ms. At 2.5 Gb/s ConWeave's stragglers have 19% of their
bytes on the slow spine (12% for all transfers). CW-Cap lowers that to
7% and the straggler gap from 20.3 to 13.2 ms. At 1 MiB the gap moves the
same way (28.7 to 42.5 ms at 5 Gb/s, 47.2 to 36.4 ms at 2.5 Gb/s).

**4. Feedback separation matters more under severe asymmetry.**
Separated beats shared NOTIFY (original Symphony) in 20, 17 and 30 of 40
runs at 10, 5 and 2.5 Gb/s with 512 KiB chunks, and in 20 and 31 of 40 at
5 and 2.5 Gb/s with 1 MiB chunks. Local-alpha Symphony shows no clear
trend.

Figures (PDF and PNG) in `results/cse599/`:
`fig-cct-vs-link-*`, `fig-cap-paired-*`, `fig-stragglers-*`,
`fig-separated-paired-*`, for 512 KiB (`512k`) and 1 MiB (`1024k`).

## Repository layout (CSE 599 parts)

```
analysis/run_profile_f.py          runner, now with --asym-gbps and the -cap treatments
analysis/straggler_analysis.py     straggler tool
analysis/analyze_asym_sweep.py     tables and figures for the sweep
scripts/run_asym_sweep.sh          full experiment
tools/manual_build.py              build without Waf or Docker
src/point-to-point/model/conweave-routing.{h,cc}   CW-Cap
scratch/network-load-balance.cc    path capacities, CONWEAVE_CAPACITY_AWARE
scratch/profile-f.h                CW-Cap switch and counter
docs/cse599/proposal.md            proposal
results/cse599/                    runs.csv, median-cct.csv, paired.csv, figures
report/                            LaTeX report (ACM sigconf) and PDF
slides/                            presentation
```

## Limitations

- Only one topology (two ToRs, two spines) and one degraded link. With
  only two paths, power-of-two sampling often picks the same path twice.
- 10 seeds per setting, so the bootstrap intervals are wide. I report
  wins out of 10 next to every median.
- The path capacities are static. CW-Cap does not know how much of the
  fast path is already in use.
- RED thresholds are the same at every link rate. Scaling them with the
  rate is another reasonable choice and could change the results.

## Credit

The simulator is based on the ConWeave artifact (Song et al., SIGCOMM
2023), which builds on the HPCC simulator from Alibaba and the TLT/IRN
switch model from KAIST. The Profile F workload, Symphony
implementation and CSE 589 evaluation are from our CSE 589 team project.
Licenses are unchanged (see `LICENSE`).
