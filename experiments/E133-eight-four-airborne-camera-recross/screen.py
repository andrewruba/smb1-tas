#!/usr/bin/env python3
"""Compare horizontal controller inputs during the stock NES 8-4 turn hop."""

import argparse
import csv
from hashlib import file_digest
from itertools import groupby
import json
from pathlib import Path
import subprocess
import sys


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
OUT = ROOT / "local/experiments/E133"
CONTROL = ROOT / "local/experiments/E120/fceux-p27-001"
MOVIE = HERE / "candidates/short-hop-anchor.fm2"
MOVIE_SHA = "d220a211fa88d2c59726b949b36080607905499745370ba92d312b34578f09f9"
BRANCH, FLOOR, END, DEADLINE = 16503, 16530, 16532, 16548
CAMERA, MOUTH = 3345, 3404 * 16 + 15
MAX_ACTIVE, MAX_TRANSITIONS = 1_000_000, 20_000_000
BUTTONS = "RLDUTSBA"
CASTLE = {"0x075f": 7, "0x075c": 3, "0x0770": 1, "0x0772": 3, "0x074e": 3, "0x000e": 8}


def digest(path):
    with path.open("rb") as stream:
        return file_digest(stream, "sha256").hexdigest()


def x_ticks(ram):
    assert ram[0x400] % 16 == 0
    return (ram[0x6D] * 256 + ram[0x86]) * 16 + ram[0x400] // 16


def movement(ram):
    speed = ram[0x57] if ram[0x57] < 128 else ram[0x57] - 256
    return x_ticks(ram), speed, ram[0x705]


def camera_x(ram):
    return ram[0x71A] * 256 + ram[0x71C]


def advance(state, direction):
    x, speed, force = state
    if direction:
        change, force = divmod(force + (416 if direction == 1 else -416), 256)
        speed = min(24, speed + change) if direction == 1 else max(-24, speed + change)
    return x + speed, speed, force


def scroll(camera, old_x, new_x):
    movement = new_x // 16 - old_x // 16
    relative = old_x // 16 - camera
    if movement > 0 and relative >= 80:
        camera += movement - int(relative < 112 and movement >= 2)
    return camera


def control():
    manifest = json.loads((CONTROL / "validation.json").read_text())
    trace = CONTROL / "trace.csv"
    runtime = json.loads((ROOT / "toolchain.json").read_text())
    assert manifest["status"] == "complete"
    assert manifest["hashes"]["movie"] == digest(MOVIE) == MOVIE_SHA
    assert manifest["hashes"]["emulator"] == runtime["fceux"]["binary_sha256"]
    assert manifest["hashes"]["rom"] == runtime["baseline"]["rom_file_sha256"]
    assert manifest["trace_sha256"] == digest(trace)
    with trace.open(newline="") as stream:
        rows = {int(row["frame"]): bytes.fromhex(row["ram_hex"]) for row in csv.DictReader(stream)
                if BRANCH <= int(row["frame"]) <= FLOOR}
    for frame in range(BRANCH + 1, FLOOR + 1):
        before, after = rows[frame - 1], rows[frame]
        assert (before[0x33], before[0x703], before[0x490], before[0x785]) == (3, 40, 255, 0)
        assert before[0x723] == 0 and before[0x755] == x_ticks(before) // 16 - camera_x(before)
        assert abs(movement(before)[1]) == before[0x700] <= 24
        assert advance(movement(before), after[0x06FC] & 3) == movement(after), frame
        assert scroll(camera_x(before), x_ticks(before), x_ticks(after)) == camera_x(after), frame
    assert rows[BRANCH][0x1D] == rows[FLOOR][0x1D] == 0
    assert all(rows[frame][0x1D] == 1 for frame in range(BRANCH + 1, FLOOR))
    return rows, manifest["trace_sha256"]


def optimistic(x, speed):
    return x + sum(max(-40, speed - 2 * n) for n in range(1, DEADLINE - FLOOR + 1))


def search(rows):
    first = rows[BRANCH]
    active = {(movement(first), False): (camera_x(first), b"")}
    counts = []
    transitions = 0
    for frame in range(BRANCH + 1, FLOOR + 1):
        next_states = {}
        for (state, passed_3456), (camera, path) in active.items():
            for direction in (2, 0, 1):
                after = advance(state, direction)
                transitions += 1
                new_camera = min(CAMERA, scroll(camera, state[0], after[0]))
                key = after, passed_3456 or after[0] >= 3457 * 16
                known = next_states.get(key)
                if known is None or known[0] < new_camera:
                    next_states[key] = new_camera, path + bytes((direction,))
        assert len(next_states) <= MAX_ACTIVE and transitions <= MAX_TRANSITIONS, (frame, len(next_states), transitions)
        active = next_states
        counts.append(dict(frame=frame, states=len(active), camera_gate=sum(v[0] == CAMERA for v in active.values())))

    ranked = sorted((optimistic(x, speed), x, speed, force, passed, path)
                    for ((x, speed, force), passed), (camera, path) in active.items() if camera == CAMERA)
    groups = {passed: [result for result in ranked if result[4] == passed] for passed in (False, True)}
    chosen = sorted(groups[False][:12] + groups[True][:12])
    leaders = [dict(bound_ticks=bound, x_ticks=x, raw_speed=speed, force=force,
                    passed_3456=passed, directions=list(path)) for bound, x, speed, force, passed, path in chosen]
    return dict(transitions=transitions, frames=counts, loaded_floor_states=len(ranked),
                loaded_floor_without_x3457=len(groups[False]),
                qualifying=sum(result[0] <= MOUTH for result in ranked), leaders=leaders)


def edits_for(directions):
    rows = [line.split("|")[2] for line in MOVIE.read_text().splitlines() if line.startswith("|")]
    pads = []
    for frame, direction in enumerate(directions, BRANCH + 1):
        original = rows[frame - 1]
        pads.append(("R" if direction == 1 else ".") + ("L" if direction == 2 else ".") + original[2:])
    edits, frame = [], BRANCH + 1
    for buttons, group in groupby(pads):
        length = sum(1 for _ in group)
        edits.append(dict(frame=frame, length=length, buttons=buttons))
        frame += length
    return edits


def config(leaders):
    trials = [dict(id=f"air{index:02d}", edits=edits_for(leader["directions"]))
              for index, leader in enumerate(leaders, 1)]
    milestones = [
        dict(id="water-loaded", kind="diagnostic", start_frame=BRANCH + 1, end_frame=END,
             when={**CASTLE, "0x0750": 2, "0x0751": 0}),
        dict(id="floor", kind="diagnostic", start_frame=FLOOR - 1, end_frame=END,
             when={**CASTLE, "0x001d": 0, "0x00ce": 128}),
    ]
    return dict(schema_version=2, branch_frame=BRANCH, end_frame=END, trials=trials,
                milestones=milestones, references={}, continuations=[],
                trace_windows=[dict(start_frame=BRANCH + 1, end_frame=END)],
                limits=dict(max_episodes=len(trials) + 1,
                            max_emulated_frames=BRANCH + (len(trials) + 2) * (END - BRANCH)))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--replay", action="store_true")
    args = parser.parse_args()
    OUT.mkdir(parents=True, exist_ok=True)
    model = OUT / "model.json"
    if not args.replay:
        rows, trace_sha = control()
        result = dict(parent_trace_sha256=trace_sha, checked_updates=FLOOR - BRANCH, **search(rows))
        with model.open("x") as stream:
            json.dump(result, stream, indent=2)
            stream.write("\n")
        print(json.dumps({key: value for key, value in result.items() if key not in ("frames", "leaders")}))
        print(json.dumps(result["leaders"][:3]))
        return
    cfg = OUT / "air.json"
    result = json.loads(model.read_text())
    with cfg.open("x") as stream:
        json.dump(config(result["leaders"]), stream, indent=2)
        stream.write("\n")
    subprocess.run([sys.executable, "scripts/try_inputs_v2.py", "--movie", str(MOVIE), "--config", str(cfg),
                    "--out", str(OUT / "air-001"), "--timeout", "180"], cwd=ROOT, check=True)


if __name__ == "__main__":
    main()
