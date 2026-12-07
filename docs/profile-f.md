# Profile F workload

Profile F exercises reroutable congestion and ring-step misalignment on a
two-path fabric. Use the [README smoke test](../README.md#run-profile-f)
for a quick check and the [ten-seed recipe](profile-f-seeds-1-10.md#reproduction)
for the full 512 KiB evaluation.

## Topology and perturbations

Each host has one 10 Gb/s NIC. ToRs 12 and 13 each connect to spines 14
and 15 over 10 Gb/s links. Every link has 1 µs one-way propagation delay.
The eight-rank ring alternates between racks in the order
`0 → 4 → 1 → 5 → 2 → 6 → 3 → 7 → 0`.

The ring starts at 10 ms. Seven reduce-scatter steps and seven all-gather
steps produce 112 transfers. At 512 KiB per transfer, each rank contributes
4 MiB and the ring sends 56 MiB of payload across racks. A rank can issue its
next step after the predecessor transfer is ACKed and any local processing
delay has elapsed.

| Scenario | Hotspot | Rank skew |
| --- | --- | --- |
| `clean` | Off | Off |
| `hotspot` | On | Off |
| `skew` | Off | On |
| `both` | On | On |

- **Hotspot.** Hosts 8 and 9 each send 8 MiB to separate receivers, hosts 10
  and 11, starting at 9.95 ms. Their data follows ToR 12 → spine 14 → ToR 13,
  with ACKs on the reverse path. Collective flows use the selected routing
  policy. Spine 15 is the equal-cost alternate.
- **Rank skew.** Rank 1 (host 4) waits an additional 250 µs after each
  predecessor ACK for its 13 dependent transfers. The initial launch is
  unaffected.

The runner verifies offered traffic, pinned routes, transfer counts, and
rank-local dependency release times. It holds the workload and DCQCN
configuration fixed across treatments. Dedicated rails belong to the
separate ECMP-based Figure 4 experiments.

## Treatments

| Runner selector | Routing and congestion feedback |
| --- | --- |
| `dcqcn` | ECMP + DCQCN |
| `symphony` | ECMP + DCQCN + original Symphony |
| `conweave` | ConWeave + DCQCN |
| `conweave-symphony` | ConWeave + DCQCN + original Symphony with shared CE |
| `conweave-symphony-separated` | ConWeave + DCQCN + original Symphony with queue-only NOTIFY eligibility |

Both combined treatments let DCQCN react to CE from either marking cause.
Shared CE lets either cause trigger an otherwise eligible ConWeave NOTIFY.
Separated feedback requires a queue cause, including packets marked for
both reasons. ConWeave checks CE at destination-ToR ingress. A mark added
at that ToR's host-facing dequeue can still reach DCQCN.

The runner defaults to the three standalone treatments. The
[ten-seed recipe](profile-f-seeds-1-10.md#reproduction) explicitly selects
all five and saves the inputs and measurements for each run.

## Egress-aware alpha experiments

| Runner selector | Marking and feedback |
| --- | --- |
| `conweave-symphony-egress` | Egress-aware marking, switch-wide alpha adaptation, shared CE |
| `conweave-symphony-egress-separated` | Egress-aware marking, switch-wide alpha adaptation, queue-only NOTIFY |
| `conweave-symphony-egress-alpha` | Egress-aware marking, same-egress alpha adaptation, shared CE |
| `conweave-symphony-egress-alpha-separated` | Egress-aware marking, same-egress alpha adaptation, queue-only NOTIFY |

The same-egress variants enable `SYMPHONY_EGRESS_ALPHA 1` with adaptive
Symphony mode 3. The alpha window counts every observed collective packet
in its denominator. An outpacing packet contributes to the numerator when
an earlier step of the same collective is queued on that egress. This check
uses the pre-update progress reference and runs before the marking draw.

## Wall-clock limits and run status

The runner uses a 120-second wall-clock limit per simulator process across
all treatments and chunk sizes. Each batch writes `run-status.csv` with
`completed`, `timed_out`, or `failed` for every scheduled case. The
`wall_seconds` field measures elapsed time for the case, including output
processing. `timeout_seconds` records the limit applied to the simulator.
A timed-out case keeps its partial log and appears in the status file.
`summary.csv` contains the completed cases, and a batch with incomplete
cases exits with a nonzero status after writing both files.

## ECMP control for modified Symphony

Use `symphony-egress-alpha` for ECMP + DCQCN with egress-aware Symphony
marking and same-egress alpha adaptation. It uses the same Symphony settings
as `conweave-symphony-egress-alpha`. The ConWeave NOTIFY policy applies only
to the treatments that use ConWeave routing.

Pair `symphony-egress-alpha` with `symphony` at the same scenario, seed,
chunk size, and rank delay. This measures the combined effect of the
egress gate and local alpha under ECMP. Compare that change with the
matched ConWeave contrast between `conweave-symphony-egress-alpha` and
`conweave-symphony` to see whether the gain depends on routing.
