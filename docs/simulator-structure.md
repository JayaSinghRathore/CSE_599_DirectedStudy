# Simulator structure

The all-in-one directory bundles ns-3, Bake, PyBindGen, and NetAnim. The
experiment code and inputs live under `ns-3.19/`.

| Path | Role and entry points |
| --- | --- |
| [scratch/network-load-balance.cc](../scratch/network-load-balance.cc) | Scenario parser and simulator entry point. `RingJob`, `ScheduleRingJobs`, `StartRingIteration`, `RingStepReady`, `qp_finish`, and `CompleteRingTransfer` implement rank and iteration dependencies. |
| [config/](../config/) | Topologies, direct scenarios, report workload templates in `ring_report/`, and dedicated Symphony comparison inputs. |
| [analysis/](../analysis/) | `run_profile_f.py` runs the main experiment and `plot_profile_f_matrix.py` plots the sweep. `historical/ring/` holds `run_ring_suite.py`, `analyze_ring.py`, and `plot_ring.py` for ring validation. `historical/symphony/run_symphony_*.py` drives the earlier Symphony comparisons. |
| [rdma-driver.cc](../src/point-to-point/model/rdma-driver.cc), [rdma-queue-pair.h](../src/point-to-point/model/rdma-queue-pair.h), [ring-progress-tag.h](../src/point-to-point/model/ring-progress-tag.h) | `RdmaDriver::AddQueuePair` passes the scheduling metadata to `RdmaQueuePair`. `RingProgressTag` carries the collective ID and logical step to switches. |
| [rdma-hw.cc](../src/point-to-point/model/rdma-hw.cc) | `RdmaHw::GetNxtPacket` tags data. `ReceiveUdp` produces feedback and `ReceiveAck` processes ACKs and congestion notifications. `cnp_received_mlx` and the DCQCN rate-decrease timer handle sender response. |
| [switch-node.cc](../src/point-to-point/model/switch-node.cc), [switch-mmu.cc](../src/point-to-point/model/switch-mmu.cc) | `SwitchNode::GetOutDev` selects a path. `SwitchNotifyDequeue` combines `SymphonyMark` and `SwitchMmu::ShouldSendCN`. `StartSymphonyCollective` and `FinishSymphonyCollective` manage switch state. |
| [conweave-routing.cc](../src/point-to-point/model/conweave-routing.cc), [conweave-voq.cc](../src/point-to-point/model/conweave-voq.cc) | `ConWeaveRouting` handles path changes and `ConWeaveVOQ` buffers packets for in-network reordering. |
| `mix/output/`, `build/scratch/` | Default run artifacts and built simulator executables, respectively. |

Most implementations of network load balancing are located in the directory `./src/point-to-point/model`.

* `switch-node.h/cc`: Switching logic that includes a default multi-path routing protocol (e.g., ECMP) and DRILL.
* `switch-mmu.h/cc`: Ingress/egress admission control and PFC.
* `conga-routing.h/cc`: Conga routing protocol.
* `letflow-routing.h/cc`: Letflow routing protocol.
* `conweave-routing.h/cc`: ConWeave routing protocol.
* `conweave-voq.h/cc`: ConWeave in-network reordering buffer.
* `settings.h/cc`: Global variables for logging and debugging.
* `rdma-hw.h/cc`: RDMA-enable NIC behavior model.

<b> RNIC behavior model to out-of-order packet arrival </b>
As disussed in the paper, we observe that RNIC reacts to even a single out-of-order packet sensitively by sending CNP packet.
However, existing RDMA-NS3 simulator (HPCC, DCQCN, TLT-RDMA, etc) did not account for this.
In this simulator, we implemented that behavior in `rdma-hw.cc`.
