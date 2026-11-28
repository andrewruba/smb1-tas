#!/usr/bin/env python3
"""Compare NES controller routes around the first decorative pipe in 8-4 room three."""

import argparse
import csv
from itertools import groupby, product
import json
from pathlib import Path
import subprocess
import sys


ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "local/experiments/E213"
PARENT = ROOT / "movies/reference/happylee-smb-warps-1715M.fm2"
PARENT_HASH = "66f28af696f95f642ae962829d51a4d7071ee3255cf39b277c84c6f3ff6e191b"
HARNESS = ROOT / "scripts/try_inputs_v2.py"
TURN = ROOT / "experiments/E134-eight-four-shorter-turn-recovery/recover.py"
sys.path[:0] = [str(TURN.parent), str(HARNESS.parent)]
from recover import camera_x, digest, remaining_motion, x_ticks  # noqa: E402
from try_inputs_v2 import h, validate_config  # noqa: E402


BRANCH, WEST_END, EAST_END = 16379, 16449, 16518
RIGHT, RUN, LEFT, BRAKE, COAST = "R.......", "R.....B.", ".L......", ".L....B.", "......B."
ROOM = {"0x075f": 7, "0x075c": 3, "0x0770": 1, "0x0772": 3,
        "0x074e": 3, "0x000e": 8, "0x00b5": 1}
WATER = {"0x0750": 2, "0x0751": 0}
FLOOR = {**ROOM, "0x001d": 0, "0x00ce": 128}
EAST_FLOOR = {**FLOOR, "0x006d": 13, "0x0086": {"min": 93, "max": 178}}


def pads(mask, a):
    return mask[:-1] + ("A" if a else ".")


def west_plans():
    histories = {}
    for first_hold, jump, hold in product(range(1, 4), range(16403, 16411), range(12, 18)):
        label = f"a{first_hold}-j{jump}-a{hold}"
        histories[label] = tuple(
            pads(RIGHT if f <= 16395 else RUN, f < BRANCH + first_hold or jump <= f < jump + hold)
            for f in range(BRANCH + 1, WEST_END + 1)
        )
    assert len(histories) == len(set(histories.values())) == 144
    return histories


def event(name, first, end, when):
    return dict(id=name, kind="diagnostic", start_frame=first, end_frame=end, when=when)


def configuration(plans, end, milestones, windows):
    trials = []
    for label, history in plans.items():
        assert 0 < len(history) <= end - BRANCH
        frame = BRANCH + 1
        edits = []
        for buttons, group in groupby(history):
            length = sum(1 for _ in group)
            edits.append(dict(frame=frame, length=length, buttons=buttons))
            frame += length
        trials.append(dict(id=label, edits=edits))
    return dict(
        schema_version=2, branch_frame=BRANCH, end_frame=end, trials=trials,
        milestones=milestones, references={}, continuations=[],
        trace_windows=[dict(start_frame=first, end_frame=last) for first, last in windows],
        limits=dict(max_episodes=len(plans) + 1,
                    max_emulated_frames=BRANCH + (len(plans) + 2) * (end - BRANCH)),
    )


def west_config(plans):
    milestones = [
        event("raised-floor", 16390, 16415, {**FLOOR, "0x006d": 12,
              "0x0086": {"min": 96, "max": 191}}),
        event("high-pipe", 16418, 16438, {**ROOM, "0x001d": 0, "0x00ce": 96,
              "0x006d": 12, "0x0086": {"min": 180, "max": 220}}),
        event("west-floor", 16437, WEST_END, {**FLOOR, "0x006d": 12,
              "0x0086": {"min": 221, "max": 252}}),
    ]
    return configuration(plans, WEST_END, milestones, ((16392, 16409), (16435, WEST_END)))


def read_rows(path):
    with path.open(newline="") as stream:
        yield from csv.DictReader(stream)


def native_file(name, filename):
    directory = OUT / f"{name}-001"
    path = directory / filename
    run = json.loads((directory / "run.json").read_text())
    assert run["status"] == "complete" and run["counters"]["control_replays"] == 1
    assert run["outputs_sha256"][filename] == digest(path)
    return path


def west_leaders():
    rows = list(read_rows(native_file("west", "milestones.csv")))
    pipe_landings = {r["episode_id"] for r in rows if r["milestone_id"] == "high-pipe"}
    candidates = []
    for r in rows:
        if r["milestone_id"] != "west-floor" or r["episode_id"] in pipe_landings:
            continue
        if int(r["frame"]) <= 16448 and int(r["speed"]) == 40:
            ram = bytes.fromhex(r["ram_hex"])
            candidates.append((r["episode_id"], int(r["frame"]), ram))
    leaders = {}
    for label, frame, ram in sorted(candidates, key=lambda r: (r[1], -camera_x(r[2]), -x_ticks(r[2]), r[0])):
        movement = (frame, ram[0x705], ram[0x416])
        leaders.setdefault(movement, (label, frame))
    return list(leaders.values())[:3]


def east_plans(roots, west):
    launches = [(16461, 15), (16462, 14)]
    for jump, nominal in zip(range(16446, 16450), (30, 29, 28, 27)):
        launches.extend((jump, hold) for hold in (nominal - 1, nominal, nominal + 1))
    histories = {}
    for index, (label, landed) in enumerate(roots, 1):
        prefix = west[label][:landed - BRANCH]
        for (jump, hold), facing, coast, brake in product(
                launches, (False, True), (False, True), (0, 16491, 16494, 16497, 16500)):
            if jump <= landed or (facing and jump <= landed + 1):
                continue
            tail = []
            for frame in range(landed + 1, EAST_END + 1):
                direction = RUN
                if facing and frame == jump - 1:
                    direction = LEFT
                elif brake and frame >= brake:
                    direction = BRAKE
                elif coast and frame >= jump + 2:
                    direction = COAST
                tail.append(pads(direction, jump <= frame < jump + hold))
            key = f"r{index}-j{jump}-a{hold}-f{int(facing)}-c{int(coast)}-b{brake}"
            histories[key] = prefix + tuple(tail)
    assert len(histories) <= 840
    return histories


def east_config(plans):
    milestones = [
        event("east-floor", 16489, EAST_END, EAST_FLOOR),
        event("water", 16489, EAST_END, {**ROOM, **WATER}),
        event("loaded-floor", 16489, EAST_END, {**EAST_FLOOR, **WATER}),
    ]
    return configuration(plans, EAST_END, milestones, ((16443, 16449), (16487, EAST_END)))


def played_pose(label, frame, ram):
    speed = ram[0x57] if ram[0x57] < 128 else ram[0x57] - 256
    return dict(episode=label, frame=frame, x=x_ticks(ram) / 16, speed=speed, y=ram[0xCE],
                camera=camera_x(ram), force=ram[0x705], facing=ram[0x33])


def inspect():
    victories, cap_floors, projections = [], [], []
    for row in read_rows(native_file("east", "milestones.csv")):
        label, frame = row["episode_id"], int(row["frame"])
        if label == "baseline":
            continue
        ram = bytes.fromhex(row["ram_hex"])
        pose = played_pose(label, frame, ram)
        if row["milestone_id"] == "water":
            victories.append(pose)
        elif row["milestone_id"] == "east-floor" and pose["speed"] == 40:
            cap_floors.append(pose)
    for row in read_rows(native_file("east", "trace.csv")):
        label, frame = row["episode_id"], int(row["frame"])
        if label == "baseline" or frame < 16489:
            continue
        ram = bytes.fromhex(row["ram_hex"])
        active = ram[0x0E] == 8 and ram[0x1D] == 0 and ram[0xCE] == 128
        loaded = (ram[0x750], ram[0x751]) == (2, 0)
        if active and loaded and camera_x(ram) >= 3345 and 3422 * 16 <= x_ticks(ram) < 3507 * 16:
            pose = played_pose(label, frame, ram)
            pose["projected_deadline_x"] = (x_ticks(ram) + remaining_motion(pose["speed"], frame)) / 16
            projections.append(pose)
    return dict(earliest_running_floor=min(cap_floors, key=lambda p: (p["frame"], -p["camera"]), default=None),
                earliest_water=min(victories, key=lambda p: (p["frame"], p["x"], p["speed"]), default=None),
                best_loaded_floor=min(projections, key=lambda p: (p["projected_deadline_x"], p["frame"]), default=None))


def play(name, config):
    OUT.mkdir(parents=True, exist_ok=True)
    path = OUT / f"{name}.json"
    with path.open("x") as stream:
        json.dump(config, stream, indent=2)
        stream.write("\n")
    subprocess.run([sys.executable, str(HARNESS), "--movie", str(PARENT),
                    "--config", str(path), "--out", str(OUT / f"{name}-001"),
                    "--timeout", "180"], cwd=ROOT, check=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("check", "west", "east", "inspect"))
    args = parser.parse_args()
    assert digest(PARENT) == PARENT_HASH
    inputs = h.read_movie(PARENT)[3]
    assert inputs[BRANCH - 1][1] == 129
    west = west_plans()
    if args.stage in ("check", "west"):
        job = west_config(west)
        assert job["limits"]["max_emulated_frames"] == 26_599
        validate_config(job, inputs)
        if args.stage == "west":
            play("west", job)
            return
        sample = east_config(east_plans([("a1-j16406-a14", 16445)], west))
        validate_config(sample, inputs)
        print(dict(west_histories=len(west), east_example_histories=len(sample["trials"])))
    else:
        roots = west_leaders()
        print("Measured west-floor leaders:", roots, flush=True)
        if not roots:
            return
        if args.stage == "east":
            job = east_config(east_plans(roots, west))
            assert job["limits"]["max_emulated_frames"] <= 133_417
            validate_config(job, inputs)
            play("east", job)
        else:
            print(json.dumps(inspect(), indent=2))


if __name__ == "__main__":
    main()
