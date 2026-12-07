# CSE 599 Directed Study Proposal

**Capacity-Aware ConWeave and Straggler Analysis for Ring All-Reduce on an Asymmetric Leaf-Spine Fabric**

Jaya Singh, University of Michigan, CSE 599 (Section 179, 1 credit), Fall 2026

## Background

**What problem is the project trying to solve?**
In our CSE 589 project we combined two ideas in ns-3. ConWeave is an
in-network load balancer for RDMA. It moves a flow to another path when
it sees congestion and uses a queue at the destination ToR to keep packets
in order. Symphony is a switch mechanism for collective communication. It
marks packets of flows that run ahead of the slowest step of a ring
all-reduce, so DCQCN slows those senders down. Our evaluation (Profile F,
eight ranks, two ToRs and two spines) always used a symmetric fabric where
both spine paths have the same 10 Gb/s capacity. Real fabrics are often
not symmetric. A link can be degraded or run at a lower speed, and a
data center can mix hardware generations. ConWeave samples paths without
knowing their capacity, and the ring all-reduce waits for its slowest
transfer at each step. This project asks what happens to ConWeave and to
the ConWeave plus Symphony designs when one spine path is slower, and
whether a simple capacity-aware change to ConWeave helps.

**Why is the problem important?**
Collective completion time (CCT) decides how long a training iteration
waits on the network. In a ring every step depends on the previous one,
so one slow transfer (a straggler) delays the whole ring. On a symmetric
fabric a bad routing choice only costs a short wait in a queue. On an
asymmetric fabric a bad choice can put a transfer on a path with half or a
quarter of the capacity, so routing mistakes should cost more there.

**How does it relate to the topics covered in the CSE 589 project?**
It builds directly on the ConWeave and Symphony papers and on DCQCN,
which our project used as the congestion control. It also connects to
load balancing work that handles asymmetry, such as CONGA and weighted
ECMP (WCMP), which spread traffic in proportion to path capacity. Our
project found that the shared and separated NOTIFY treatments were close
(separated won 20 of 40 pairs at 512 KiB). One possible reason is that
NOTIFY mistakes are cheap when both paths are equal, so asymmetry is a
natural place to test that question again.

## Novelty

**What is the current state of the art and why is it not enough?**
ConWeave (SIGCOMM 2023) reroutes using power-of-two sampling among paths
that were not recently excluded by a NOTIFY. It treats all paths as equal.
CONGA and WCMP handle asymmetry for TCP-style traffic, but they do not
reorder packets inside the network and they do not know about collective
steps. Symphony helps ring steps stay aligned, but it does not change
routing. Our CSE 589 project, like the ConWeave paper, was only evaluated
on symmetric topologies, so we do not know how these designs behave when
path capacity differs.

**What is the new technical idea?**
I add three things on top of the CSE 589 code base.

1. *Asymmetric fabric scenario.* A runner option that lowers the rate of
   one ToR to spine link (13 to 15) to 5 or 2.5 Gb/s while keeping every
   other setting the same. Only the capacity changes.
2. *Capacity-aware ConWeave (CW-Cap).* The control plane gives each source
   ToR the bottleneck capacity of every path. When ConWeave picks two
   candidate paths, CW-Cap samples them in proportion to capacity, and if
   both are usable it keeps the one with more capacity. When all paths
   have equal capacity CW-Cap falls back to the original code, so on a
   symmetric fabric it gives exactly the same result as ConWeave.
3. *Straggler analysis tool.* For every run it finds the last transfer of
   each of the 14 ring steps, how long that transfer held up the step,
   and what share of its bytes used the slow spine. This explains a CCT
   change instead of only reporting it.

The hypothesis is that on an asymmetric fabric, ConWeave will place too
many transfers on the slow path, those transfers will become stragglers,
and CW-Cap will reduce CCT by moving them to the fast path. If the
hypothesis is wrong, the straggler tool should show why.

## Plan

**What will I implement and with what tools?**
C++ changes in ns-3.19 (`conweave-routing.cc/.h`,
`scratch/network-load-balance.cc`, `scratch/profile-f.h`), Python 3
changes to the Profile F runner, a new straggler analysis module and a
sweep analysis script (NumPy, Matplotlib). I also wrote a small build
script so the simulator can be built without Waf, Python 2 or Docker,
because those were not available on every machine I used.

**What questions will the evaluation answer?**

1. How much does a slower spine link increase CCT for ECMP, ConWeave and
   the ConWeave plus Symphony designs?
2. Does CW-Cap reduce CCT compared to ConWeave on an asymmetric fabric,
   and does it change nothing on a symmetric fabric?
3. Does the shared vs separated NOTIFY choice matter more when the paths
   have different capacity?
4. Are the stragglers on the slow path, and does the straggler gap
   explain the CCT differences?

**Evaluation strategy.**
Profile F from the CSE 589 project: 8 ranks, single-NIC hosts, 2 ToRs,
2 spines, ring all-reduce with 112 transfers, DCQCN, four scenarios
(clean, hotspot, rank skew, both). The slow link (ToR 13 to spine 15) is
set to 10 (symmetric), 5 and 2.5 Gb/s. Chunk sizes are 512 KiB and
1 MiB. Seeds 1 to 10. Treatments: ECMP + DCQCN, ConWeave, ConWeave with
original Symphony (shared and separated NOTIFY), ConWeave with
local-alpha Symphony (shared and separated), and CW-Cap versions of
ConWeave, ConWeave + Symphony separated and ConWeave + local-alpha
separated. This is about 1,900 simulation runs. Before running the new
experiments I check that my build reproduces the committed CSE 589
results exactly.

**What does success look like?**
I compare designs with the same paired method as the CSE 589 project:
improvement = 100 x (reference CCT - tested CCT) / reference CCT, matched
by scenario, chunk, link speed and seed, with the median, a bootstrap
95% interval and the number of wins out of 10. Success means:
(a) all runs complete and the symmetric runs match the CSE 589 data,
(b) CW-Cap is identical to ConWeave at 10 Gb/s,
(c) a clear answer, positive or negative, on whether CW-Cap lowers CCT at
5 and 2.5 Gb/s, supported by the straggler metrics, and
(d) a reproducible repository, a six-page report and a presentation.

## Milestones (about 3 to 4 hours per week)

| Week | Work |
| --- | --- |
| 1 | Read the ConWeave path selection code, build the simulator, reproduce CSE 589 results |
| 2 | Add the asymmetric link option, run a small pilot |
| 3 | Implement CW-Cap, check that it is identical to ConWeave on a symmetric fabric |
| 4 | Write the straggler analysis tool |
| 5 | Run the full sweep, write the analysis script and figures |
| 6 | Write the report, README and slides, present to advisor |
