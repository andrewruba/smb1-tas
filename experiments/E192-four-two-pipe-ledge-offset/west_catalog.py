#!/usr/bin/env python3
"""Collect the westward first-pipe results and check the selected replay."""

import json

from catalog import replay, snapshot
from ledge import BRANCH, OUT, SEEDS, contacts, digest, rows
from west import FIRST_SUPPORT


WITNESS = "t0-7060x9-a1"


def unsnapped_y(row):
    ram = bytes.fromhex(row["ram_hex"])
    y, y_speed, position_fraction, speed_fraction, gravity = (
        ram[address] for address in (0xCE, 0x9F, 0x416, 0x433, 0x709)
    )
    results = []
    for frame in (7089, 7090):
        carry, position_fraction = divmod(position_fraction + speed_fraction, 256)
        y += y_speed + carry
        carry, speed_fraction = divmod(speed_fraction + gravity, 256)
        y_speed += carry
        results.append(dict(frame=frame, y=y))
    return results


def measure(seed):
    folder = OUT / f"west-{seed}-001"
    manifest = folder / "run.json"
    run = json.loads(manifest.read_text())
    assert run["status"] == "complete" and run["counters"]["control_replays"] == 1
    milestone_file, trace = folder / "milestones.csv", folder / "trace.csv"
    assert all(digest(path) == run["outputs_sha256"][path.name] for path in (milestone_file, trace))
    events = [row for row in rows(milestone_file) if row["episode_id"] != "baseline"]
    support = [row for row in events if row["milestone_id"] == FIRST_SUPPORT]
    live = [row for row in events if row["milestone_id"] == "live-end"]
    assert not any(row["milestone_id"] in {"low-pose", "low-ledge"} for row in events)
    western = min(support, key=lambda row: snapshot(row)["x"])
    result = dict(folder=folder.name, manifest_sha256=digest(manifest), trace_sha256=digest(trace),
                  changed_histories=run["distinct_movie_count"] - 1,
                  emulated_updates=run["counters"]["emulated_frames"], first_pipe_supports=len(support),
                  descending_low_poses=0, best_end_separation=max(snapshot(row)["separation"] for row in live),
                  westernmost_support=dict(episode=western["episode_id"], **snapshot(western)))
    if seed == "left":
        assert western["episode_id"] == WITNESS
        native = {int(row["frame"]): row for row in rows(trace) if row["episode_id"] == WITNESS}
        result["projection_without_ledge"] = unsnapped_y(native[7088])
        result["replay"] = replay("western-first-pipe", WITNESS, (7069, 7086, 7088, 7089, 7100),
                                  run, native, first=BRANCH)
    return result


if __name__ == "__main__":
    assert not list(contacts("west", FIRST_SUPPORT))
    print(json.dumps({seed: measure(seed) for seed in SEEDS}, indent=2))
