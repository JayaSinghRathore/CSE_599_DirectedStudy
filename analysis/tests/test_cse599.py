"""Unit tests for the CSE 599 additions: asymmetric topology, CW-Cap
treatments and the straggler analysis."""

import csv
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace

from analysis.run_profile_f import (CAPACITY_AWARE_TREATMENTS, CONFIG,
                                    QUEUE_ONLY_NOTIFY_TREATMENTS, asymmetric_topology,
                                    configure)
from analysis.straggler_analysis import analyze_run


def runner_args(**extra):
    args = SimpleNamespace(
        skew_rank=1, skew_ns=250_000, chunk=524288, seed=1, reply_extra_us=40,
        flush_extra_us=16, path_pause_us=80, expiry_us=1000, default_voq_us=500,
        mark_provenance=False, pilot_detail=False)
    for key, value in extra.items():
        setattr(args, key, value)
    return args


class AsymmetricTopologyTests(unittest.TestCase):
    def test_only_the_chosen_link_changes(self):
        args = runner_args(asym_link=(13, 15), asym_bps=2_500_000_000)
        old = (CONFIG / "profile_f_topology.txt").read_text().splitlines()
        new = asymmetric_topology(args).splitlines()
        changed = [(a, b) for a, b in zip(old, new) if a.split() != b.split()]
        self.assertEqual(len(old), len(new))
        self.assertEqual(len(changed), 1)
        self.assertEqual(changed[0][1].split(), ["13", "15", "2500000000bps", "1000ns", "0"])

    def test_unknown_link_is_rejected(self):
        args = runner_args(asym_link=(12, 13), asym_bps=5_000_000_000)
        with self.assertRaises(ValueError):
            asymmetric_topology(args)

    def test_red_maps_cover_both_rates(self):
        args = runner_args(asym_bps=5_000_000_000, topology=Path("topo.txt"))
        with tempfile.TemporaryDirectory() as tmp:
            text, _ = configure(args, "clean", "conweave", Path(tmp))
        lines = dict(line.split(" ", 1) for line in text.splitlines())
        self.assertEqual(lines["KMAX_MAP"], "2 10000000000 100 5000000000 100")
        self.assertEqual(lines["KMIN_MAP"], "2 10000000000 50 5000000000 50")
        self.assertEqual(lines["TOPOLOGY_FILE"], "topo.txt")


class CapacityTreatmentTests(unittest.TestCase):
    def test_cap_treatments_differ_only_by_the_capacity_flag(self):
        args = runner_args()
        for cap in sorted(CAPACITY_AWARE_TREATMENTS):
            base = cap[:-len("-cap")]
            with tempfile.TemporaryDirectory() as tmp:
                a, _ = configure(args, "both", cap, Path(tmp))
                b, _ = configure(args, "both", base, Path(tmp))
            extra = set(a.splitlines()) - set(b.splitlines())
            self.assertEqual(extra, {"CONWEAVE_CAPACITY_AWARE 1"}, cap)
            self.assertEqual(set(b.splitlines()) - set(a.splitlines()), set(), cap)
            self.assertEqual(cap in QUEUE_ONLY_NOTIFY_TREATMENTS,
                             base in QUEUE_ONLY_NOTIFY_TREATMENTS)


class StragglerTests(unittest.TestCase):
    def write(self, path, rows):
        with open(path, "w", newline="") as f:
            w = csv.DictWriter(f, fieldnames=list(rows[0]))
            w.writeheader()
            w.writerows(rows)

    def test_straggler_gap_and_slow_share(self):
        with tempfile.TemporaryDirectory() as tmp:
            folder = Path(tmp)
            # one step, three transfers; flow 2 finishes last and is all on spine 15
            transfers = [
                {"flow_id": 0, "step": 0, "phase": "reduce-scatter", "completion_ns": 100},
                {"flow_id": 1, "step": 0, "phase": "reduce-scatter", "completion_ns": 200},
                {"flow_id": 2, "step": 0, "phase": "reduce-scatter", "completion_ns": 500},
            ]
            paths = [
                {"flow_id": 0, "switch": 12, "spine": 14, "wire_bytes": 1000},
                {"flow_id": 1, "switch": 12, "spine": 14, "wire_bytes": 500},
                {"flow_id": 1, "switch": 12, "spine": 15, "wire_bytes": 500},
                {"flow_id": 2, "switch": 12, "spine": 15, "wire_bytes": 1000},
            ]
            self.write(folder / "transfers.csv", transfers)
            self.write(folder / "flow_paths.csv", paths)
            r = analyze_run(folder)
        self.assertEqual(r["steps"], 1)
        self.assertAlmostEqual(r["straggler_gap_ms"], (500 - 200) / 1e6)
        self.assertEqual(r["slow_straggler_steps"], 1)
        self.assertAlmostEqual(r["straggler_slow_share"], 1.0)
        self.assertAlmostEqual(r["other_slow_share"], 0.25)
        self.assertAlmostEqual(r["transfer_slow_share"], 0.5)


if __name__ == "__main__":
    unittest.main()
