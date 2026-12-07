#!/usr/bin/env python3
"""Build a log-only Profile F probe for per-step occupancy at Symphony marks."""

from analysis.diagnostics import build_profile_f_ordering_probe as builder


QUEUE_HOOK = """void SwitchNode::NotifySymphonyQueue(uint32_t port, uint32_t queue, Ptr<const Packet> p,
                                     bool enqueue) {
"""

QUEUE_PROBE = r"""namespace {
struct MarkQueueOccupancy {
    uint64_t packets = 0;
    uint64_t bytes = 0;
};
using MarkQueueKey = std::tuple<uint32_t, uint32_t, uint32_t>;
static std::map<MarkQueueKey, std::map<uint32_t, MarkQueueOccupancy>> markQueues;
}

""" + QUEUE_HOOK + r"""    if (m_symphonyMode == 2 && queue != 0) {
        RingProgressTag auditTag;
        if (p->PeekPacketTag(auditTag)) {
            const auto audit = auditTag.GetProgress();
            const auto key = std::make_tuple(GetId(), port, audit.collectiveId);
            if (enqueue) {
                auto &occupancy = markQueues[key][audit.step];
                ++occupancy.packets;
                occupancy.bytes += p->GetSize();
            } else {
                auto &steps = markQueues.at(key);
                auto &occupancy = steps.at(audit.step);
                if (occupancy.packets == 0 || occupancy.bytes < p->GetSize()) {
                    throw std::logic_error("Invalid per-step egress queue accounting");
                }
                occupancy.bytes -= p->GetSize();
                if (--occupancy.packets == 0) {
                    if (occupancy.bytes != 0) {
                        throw std::logic_error("Nonempty byte count for an empty step queue");
                    }
                    steps.erase(audit.step);
                }
                if (steps.empty()) markQueues.erase(key);
            }
        }
    }
"""

MARK_DECISION = "    const bool symphonyMark = m_symphonyMode >= 2 && selected && gate;\n"
MARK_PROBE = MARK_DECISION + r"""    if (m_symphonyMode == 2 && symphonyMark) {
        const auto queue = markQueues.find(std::make_tuple(GetId(), egress, collective));
        p->PeekPacketTag(flow);
        std::cout << "SYMPHONY_MARK_QUEUE time_ns=" << now << " switch=" << GetId()
                  << " egress=" << egress << " packet_uid=" << p->GetUid()
                  << " flow_id=" << flow.GetId() << " collective=" << collective
                  << " step=" << step << " reference_step=" << progress.stepMin
                  << " total_queue_bytes=" << CalculateInterfaceLoad(egress)
                  << " queued_steps=";
        if (queue == markQueues.end()) {
            std::cout << "-";
        } else {
            bool first = true;
            for (const auto &entry : queue->second) {
                if (!first) std::cout << ",";
                first = false;
                std::cout << entry.first << ":" << entry.second.packets << ":" << entry.second.bytes;
            }
        }
        std::cout << '\n';
    }
"""


if __name__ == "__main__":
    builder.PROBES = {
        "switch-node": [(QUEUE_HOOK, QUEUE_PROBE), (MARK_DECISION, MARK_PROBE)],
    }
    builder.main()
