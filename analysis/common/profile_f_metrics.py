"""CSV, trace and sender recovery helpers shared by Profile F analyses."""

import csv
from collections import defaultdict


def write_csv(path, rows):
    with path.open("w") as stream:
        if rows:
            writer = csv.DictWriter(stream, fieldnames=list(rows[0]))
            writer.writeheader()
            writer.writerows(rows)


def read_csv(path):
    with path.open() as stream:
        return [{k: int(v) if v.lstrip("-").isdigit() else v for k, v in row.items()}
                for row in csv.DictReader(stream)]


def records(path, prefixes):
    with path.open() as stream:
        for line in stream:
            name, _, rest = line.partition(" ")
            if name in prefixes:
                fields = dict(item.split("=", 1) for item in rest.split())
                yield name, {k: int(v) if v.lstrip("-").isdigit() else v
                             for k, v in fields.items()}


def same_behavior(folder, reference):
    files = ("summary.json", "ports.csv", "rates.csv", "transfers.csv", "dependency_waits.csv",
             "notifications.csv", "path_exclusions.csv", "path_updates.csv",
             "forwarded_reroutes.csv", "flow_paths.csv", "voq_residence.csv", "fct.txt",
             "cnp.txt", "pfc.txt")
    mismatches = [name for name in files
                  if (folder / name).read_bytes() != (reference / name).read_bytes()]
    if mismatches:
        raise ValueError(f"{folder} differs from {reference}: {', '.join(mismatches)}")


def recoveries(events, transfers):
    cnps, cuts, recovery = (defaultdict(list) for _ in range(3))
    for name, table in (("SYMPHONY_CNP", cnps), ("SYMPHONY_RATE", cuts),
                        ("SYMPHONY_RECOVERY", recovery)):
        for row in events[name]:
            table[row["flow_id"]].append(row)
    rows = []
    for transfer in transfers:
        flow, end = transfer["flow_id"], transfer["completion_ns"]
        feedback = [r for r in cnps[flow] if not r["finished"] and r["time_ns"] < end]
        last = feedback[-1] if feedback else None
        changes = [r for r in recovery[flow] if r["time_ns"] < end]
        after = [r for r in changes if last is not None and r["time_ns"] > last["time_ns"]]
        rows.append({
            "flow_id": flow, "completion_ns": end, "cnps": len(feedback),
            "rate_cuts": sum(r["time_ns"] < end for r in cuts[flow]),
            "recovery_events": len(changes), "recovery_events_after_last_cnp": len(after),
            "last_cnp_ns": last["time_ns"] if last else None,
            "post_cnp_ns": end - last["time_ns"] if last else None,
            "post_cnp_payload_bytes": transfer["bytes"] - last["tx_payload_bytes"] if last else None,
            "first_recovery_after_last_cnp_ns": after[0]["time_ns"] - last["time_ns"] if after else None,
            "max_recovery_bps_after_last_cnp": max((r["after_bps"] for r in after), default=None),
        })
    return rows
