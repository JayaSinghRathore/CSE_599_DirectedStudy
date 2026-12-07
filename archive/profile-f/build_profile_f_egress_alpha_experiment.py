#!/usr/bin/env python3
"""Build a separate simulator with same-egress outpacing counts in mode 3."""

import build_profile_f_ordering_probe as builder


WINDOW_HOOK = "    if (progress.window != window) {\n"

if __name__ == "__main__":
    builder.PROBES = {
        "switch-node": [
            (
                "void SwitchNode::StartSymphonyCollective(uint32_t collective) {",
                """static std::map<std::pair<uint32_t, uint32_t>, uint64_t> originalOutpacing;

void SwitchNode::StartSymphonyCollective(uint32_t collective) {""",
            ),
            (
                "    m_symphonyProgress.erase(collective);",
                """    m_symphonyProgress.erase(collective);
    originalOutpacing.erase({GetId(), collective});""",
            ),
            (
                WINDOW_HOOK,
                """    const bool localAdaptation = adapt && m_symphonyMode == 3;
    uint64_t *original = localAdaptation ? &originalOutpacing[{GetId(), collective}] : nullptr;
""" + WINDOW_HOOK,
            ),
            (
                "            progress.total = 0;\n            progress.outpacing = 0;",
                r"""            if (original) {
                std::cout << "SYMPHONY_ALPHA_POPULATION switch=" << GetId()
                          << " collective_id=" << collective << " window=" << progress.window
                          << " total=" << progress.total << " original_outpacing=" << *original
                          << " local_outpacing=" << progress.outpacing
                          << " alpha_before=" << alphaBefore << " alpha_after=" << progress.alpha
                          << '\n';
                *original = 0;
            }
            progress.total = 0;
            progress.outpacing = 0;""",
            ),
            (
                "        progress.outpacing += step > previousStep;",
                """        const bool outpacingBeforeUpdate = step > previousStep;
        if (original) *original += outpacingBeforeUpdate;
        progress.outpacing += outpacingBeforeUpdate &&
            (!localAdaptation || CountEarlierQueued(egress, collective, step) > 0);""",
            ),
        ]
    }
    builder.main()
