#!/usr/bin/env python3
"""Check stock 1-1 movement from bonus-pipe exit through the first floor."""

import argparse
import csv
from dataclasses import replace
from functools import cache
import json
from pathlib import Path
import sys


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / "experiments/E127-one-one-flag-contact-model"))
import screen as model  # noqa: E402


START, END = 1048, 1086
TARGET = 2669 * 16 + 9
MAX_LAYER, MAX_TRANSITIONS = 600_000, 8_000_000
COLUMNS = "local/experiments/E025/fresh-r000-001/columns.csv"
CONTROLS = (
    "local/experiments/E157/fceux-hop-001/trace.csv",
    "local/experiments/E157/fceux-ground-001/trace.csv",
    "local/experiments/E171/fceux-lead-002/trace.csv",
)


def rows(path):
    with (ROOT / path).open(newline="") as stream:
        yield from csv.DictReader(stream)


def check_dependencies():
    pins = json.loads((HERE / "definition.json").read_text())["sha256"]
    for path, expected in pins.items():
        assert model.digest(ROOT / path) == expected, path


def load_surface():
    columns = {
        int(row["world_column"]): bytes.fromhex(row["tiles_hex"])
        for row in rows(COLUMNS)
        if row["visit"] == "4" and 160 <= int(row["world_column"]) <= 168
    }
    assert set(columns) == set(range(160, 169))
    assert (columns[163][9], columns[164][9], columns[168][7]) == (0x12, 0x13, 0x51)

    def tile(x, y):
        if 2560 <= x < 2704 and 32 <= y < 240:
            return columns[x // 16][(y - 32) // 16]
        return 0

    model.tile = tile


def move_before_contact(pose, pad):
    held_a = bool(pad & 128)
    if pose.movement.state == 0:
        if not held_a or pose.previous_a:
            return replace(pose, movement=model.motion(pose.movement, pad), previous_a=held_a)
        return model.airborne(pose, pad, True)
    return model.airborne(pose, pad, False)


def check_observations():
    starts = set()
    matched = 0
    for path in CONTROLS:
        trace = {int(row["frame"]): bytes.fromhex(row["ram_hex"]) for row in rows(path)
                 if START <= int(row["frame"]) <= END}
        assert sorted(trace) == list(range(START, END + 1)), path
        starts.add(model.pose(trace[START]))
        for frame in range(START + 1, END + 1):
            pad = trace[frame][0x6FC]
            before = model.pose(trace[frame - 1])
            moved = move_before_contact(before, pad)
            actual = (model.pose(trace[frame]), trace[frame][0x0E])
            assert model.contact(moved) == model.step(before, pad) == actual, (path, frame)
            matched += 1
    assert len(starts) == 1
    start = starts.pop()
    assert start == model.Pose(model.Horizontal(2616 * 16, speed=0, force=0, cache=0,
                                                 moving=0, state=0, running=0),
                               144, 0, 0, 0, 0, 40, 0, False)
    return start, matched


@cache
def advance_bound(speed, left):
    if left == 0:
        return 0
    accelerated = min(40, max(0, speed) + 2)
    return max(accelerated + advance_bound(accelerated, left - 1),
               16 + advance_bound(0, left - 1))


def search(start):
    frontier = {start: b""}
    transitions = 0
    layers = []
    skipped_brick = 0
    for frame in range(START + 1, END + 1):
        following = {}
        for pose, path in frontier.items():
            for pad in model.choices(pose.movement.state == 0):
                if transitions == MAX_TRANSITIONS:
                    return {"complete": False, "limit": "transitions", "frame": frame,
                            "transitions": transitions, "layers": layers, "skipped_brick": skipped_brick}
                transitions += 1
                moved = move_before_contact(pose, pad)
                if moved.movement.x16 // 16 >= 2675 and 112 <= moved.y <= 141:
                    skipped_brick += 1
                    continue
                after, engine = model.contact(moved)
                assert engine == 8
                speed = after.movement.speed
                if after.movement.x16 + advance_bound(speed, END - frame) < TARGET:
                    continue
                if after in following:
                    continue
                if len(following) == MAX_LAYER:
                    return {"complete": False, "limit": "layer", "frame": frame,
                            "transitions": transitions, "layers": layers, "skipped_brick": skipped_brick}
                following[after] = path + bytes((pad,))
        frontier = following
        layers.append({"frame": frame, "poses": len(frontier), "transitions": transitions})

    qualifying = [(pose, path) for pose, path in frontier.items()
                  if pose.movement.speed == 40 and pose.movement.state == 0 and pose.y == 176]
    qualifying.sort(key=lambda item: (-item[0].movement.x16, item[1]))
    return {"complete": skipped_brick == 0, "transitions": transitions, "layers": layers,
            "skipped_brick": skipped_brick, "terminal_poses": len(frontier),
            "qualifying": len(qualifying), "witnesses": [
                {"x": pose.movement.x16 / 16, "force": pose.movement.force,
                 "facing": pose.movement.facing, "pads": list(path)}
                for pose, path in qualifying[:12]]}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=("check", "model"))
    args = parser.parse_args()
    check_dependencies()
    load_surface()
    start, matched = check_observations()
    report = {"saved_updates_matched": matched, "target_x": TARGET / 16}
    if args.mode == "model":
        report.update(search(start))
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
