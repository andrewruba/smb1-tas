#!/usr/bin/env python3
"""Check later controller choices from the measured fast first hop."""

import csv
from functools import cache
import json
from pathlib import Path
import sys


ROOT = Path(__file__).resolve().parents[2]
LOCAL = ROOT / "local/experiments"
OUT = LOCAL / "E157"
sys.path.insert(0, str(ROOT / "experiments/E127-one-one-flag-contact-model"))
import screen as model  # noqa: E402


FIRST, END = 1069, 1086
POSITION = 2669 * 16 + 1
MAX_STATES, MAX_TRANSITIONS = 250_000, 2_000_000


def rows(path):
    with path.open(newline="") as stream:
        yield from csv.DictReader(stream)


def use_surface_terrain():
    source = LOCAL / "E025/fresh-r000-001"
    path = source / "columns.csv"
    report = json.loads((source / "validation.json").read_text())
    assert model.digest(path) == report["output_sha256"][path.name]
    columns = {int(row["world_column"]): bytes.fromhex(row["tiles_hex"]) for row in rows(path)
               if row["visit"] == "4" and 160 <= int(row["world_column"]) <= 167}
    assert set(columns) == set(range(160, 168))
    assert (columns[163][9], columns[164][9]) == (0x12, 0x13)

    def surface_tile(x, y):
        if 2560 <= x < 2688 and 32 <= y < 240:
            return columns[x // 16][(y - 32) // 16]
        return 0

    model.tile = surface_tile


def observations():
    native = OUT / "runoff-001"
    report = json.loads((native / "run.json").read_text())
    path = native / "trace.csv"
    assert report["status"] == "complete" and model.digest(path) == report["outputs_sha256"][path.name]
    wanted = {"baseline", "e090-comparison", "j1050-p5-a1-l1072"}
    traces = {label: {} for label in wanted}
    for row in rows(path):
        f, label = int(row["frame"]), row["episode_id"]
        if FIRST <= f <= END and label in wanted:
            traces[label][f] = bytes.fromhex(row["ram_hex"])
    folder = OUT / "fceux-hop-001"
    pin = json.loads((folder / "validation.json").read_text())
    path = folder / "trace.csv"
    assert pin["status"] == "complete" and model.digest(path) == pin["trace_sha256"]
    traces["pinned-hop"] = {int(r["frame"]): bytes.fromhex(r["ram_hex"]) for r in rows(path)
                            if FIRST <= int(r["frame"]) <= END}
    for label, trace in traces.items():
        for f in range(FIRST + 1, END + 1):
            prev, ram = trace[f - 1], trace[f]
            assert model.step(model.pose(prev), ram[0x6FC]) == (model.pose(ram), 8), (label, f)
    return traces


@cache
def advance_bound(speed, count):
    if count == 0:
        return 0
    faster = min(40, max(0, speed) + 2)
    return max(faster + advance_bound(faster, count - 1), 16 + advance_bound(0, count - 1))


def search(start):
    frontier = {start: b""}
    transitions = 0
    for f in range(FIRST + 1, END + 1):
        following = {}
        for pose, path in frontier.items():
            for pad in model.choices(pose.movement.state == 0):
                after, engine = model.step(pose, pad)
                assert engine == 8
                transitions += 1
                x = after.movement.x16
                if x + advance_bound(after.movement.speed, END - f) < POSITION:
                    continue
                following.setdefault(after, path + bytes((pad,)))
        assert len(following) <= MAX_STATES and transitions <= MAX_TRANSITIONS, (f, len(following), transitions)
        frontier = following

    floor = [(pose, path) for pose, path in frontier.items()
             if pose.movement.state == 0 and pose.y == 176 and pose.movement.speed == 40]
    assert floor
    pose, path = max(floor, key=lambda item: item[0].movement.x16)
    return dict(transitions=transitions, matching_saved_updates=4 * (END - FIRST), qualifying_floor_states=len(floor),
                maximum_x=pose.movement.x16 / 16, best_pads=list(path))


if __name__ == "__main__":
    use_surface_terrain()
    traces = observations()
    report = search(model.pose(traces["e090-comparison"][FIRST]))
    with (OUT / "lip-model.json").open("x") as stream:
        json.dump(report, stream, indent=2)
        stream.write("\n")
    print(json.dumps(report, indent=2))
