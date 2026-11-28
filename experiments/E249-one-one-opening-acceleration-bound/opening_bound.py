#!/usr/bin/env python3
"""Check exact original NES 1-1 opening acceleration on its flat floor."""

import argparse
import csv
from itertools import groupby
import json
from pathlib import Path
import subprocess
import sys


ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "experiments/E146-four-two-warp-opening-jumps"), str(ROOT / "scripts")]
import opening as drive
from try_inputs_v2 import h, validate_config


OUT = ROOT / "local/experiments/E249"
STOCK = ROOT / "movies/reference/happylee-smb-warps-1715M.fm2"
CONTROL = OUT / "fceux-control-001"
START, END = 196, 228
RUN_X, PIPE_X = 78 * 16 + 1, 78 * 16 + 8
MAX_STATES, MAX_MOVES = 1_000_000, 40_000_000


def rows(path):
    with path.open(newline="") as source:
        yield from csv.DictReader(source)


def vertical(current, launches, cache, a, old_a):
    if launches:
        current = drive.fall(drive.leap(cache), True)
    elif current is not None:
        current = drive.fall(current, a and old_a)
    if current is None:
        return None
    y, vy, *_ = current
    if 176 <= y <= 180 and vy >= 0:
        return None
    return current


def control():
    toolchain = json.loads((ROOT / "toolchain.json").read_text())
    meta = json.loads((CONTROL / "validation.json").read_text())
    path = CONTROL / "trace.csv"
    assert meta["status"] == "complete" and meta["trace_sha256"] == drive.physics.digest(path)
    assert meta["hashes"]["movie"] == drive.physics.digest(STOCK) == toolchain["baseline"]["movie_sha256"]
    assert meta["hashes"]["rom"] == toolchain["baseline"]["rom_file_sha256"]
    assert meta["hashes"]["emulator"] == toolchain["fceux"]["binary_sha256"]
    captured = {int(r["frame"]): bytes.fromhex(r["ram_hex"]) for r in rows(path)}
    assert list(captured) == list(range(START, 241))
    first = captured[START]
    assert first[0x1D] == 0 and first[0xCE] == 176 and first[0x0D] == 0
    assert drive.physics.ram_state(first) == (0, 0, 0, 1, 0, False, 0)
    assert drive.physics.position(first) == 40 * 16
    assert (drive.physics.position(captured[END]), captured[END][0x57]) == (RUN_X, 40)
    for frame in range(START, END + 1):
        ram = captured[frame]
        for col in range(9):
            data = bytes(ram[0x500 + col + row * 16] for row in range(13))
            assert data == bytes.fromhex("00000000000000000000005454"), (frame, col, data.hex())
        for slot in range(6):
            if ram[0x0F + slot]:
                x = 256 * ram[0x6E + slot] + ram[0x87 + slot]
                assert x >= 140, (frame, slot, x)
    for frame in range(START + 1, END + 1):
        before, after = captured[frame - 1], captured[frame]
        assert all(r[0x0E] == 8 and r[0xB5] == 1 and r[0x490] == 255 for r in (before, after))
        pose, height = drive.physics.ram_state(before), drive.observed_vertical(before)
        raw = after[0x6FC]
        a, prior_a = bool(raw & 128), bool(before[0x0D] & 128)
        ground = height is None
        launch = ground and a and not prior_a
        moved = drive.physics.advance(pose, drive.physics.input_class(raw, ground, ground and not launch))
        assert moved == drive.physics.ram_state(after)
        assert drive.physics.position(before) + moved[0] == drive.physics.position(after)
        assert vertical(height, launch, pose[2], a, prior_a) == drive.observed_vertical(after)
    return captured, meta["trace_sha256"]


def screen(captured, trace_hash):
    initial = captured[START]
    nodes = {(drive.physics.ram_state(initial), None, False): (drive.physics.position(initial), b"")}
    layers, transitions, last = [], 0, START
    for frame in range(START + 1, END + 1):
        following = {}
        for (motion, height, old_a), (x, pads) in nodes.items():
            ground = height is None
            values = (False, True) if ground or (height[1] < 0 and height[4] != height[5]) else (False,)
            for a in values:
                launch = ground and a and not old_a
                for moved, raw in drive.choices(motion, ground, launch):
                    transitions += 1
                    position = x + moved[0]
                    if position < 16 * 16:
                        continue
                    after = vertical(height, launch, motion[2], a, old_a)
                    airtime = drive.earliest_ground(after) if frame < END else 0
                    remaining = drive.remaining(drive.END - (END - frame), moved[0], moved[2], airtime)
                    if position + remaining < RUN_X:
                        continue
                    stored = following.get((moved, after, a))
                    if stored is None or position > stored[0]:
                        following[(moved, after, a)] = position, pads + bytes((raw | (128 if a else 0),))
            if transitions >= MAX_MOVES or len(following) > MAX_STATES:
                break
        if transitions >= MAX_MOVES or len(following) > MAX_STATES:
            break
        nodes, last = following, frame
        layers.append(dict(frame=frame, states=len(nodes), furthest=max(x for x, _ in nodes.values()) / 16))
    original = tuple(captured[f][0x6FC] for f in range(START + 1, END + 1))
    leaders = []
    if last == END:
        for (motion, height, a), (position, pads) in sorted(
                nodes.items(), key=lambda pair: (-pair[1][0], -pair[0][0][0])):
            leaders.append(dict(x=position / 16, motion=motion, vertical=height, previous_a=a,
                                inputs=list(pads), different=tuple(pads) != original))
    return dict(reference_trace=trace_hash, validation_updates=END - START, complete=last == END,
                transitions=transitions, layers=layers, final_states=len(leaders),
                qualifies=sum(row["x"] >= PIPE_X / 16 and row["motion"][0] == 40 for row in leaders),
                leaders=leaders[:16])


def replay_job(result):
    useful = [row for row in result["leaders"] if row["different"]]
    if not useful:
        return None
    selected = useful[:8] if result["qualifies"] else useful[:1]
    trials = []
    for index, row in enumerate(selected, 1):
        frame, edits = START + 1, []
        for raw, group in groupby(row["inputs"]):
            length = sum(1 for _ in group)
            edits.append(dict(frame=frame, length=length, buttons=drive.physics.mask(raw)))
            frame += length
        trials.append(dict(id=f"opening-{index}", edits=edits))
    trace = dict(start_frame=START, end_frame=240)
    milestones = [dict(id="running-checkpoint", kind="diagnostic", start_frame=END, end_frame=END,
                       when={"0x000e": 8, "0x075f": 0, "0x075c": 0, "0x0057": 40})]
    return dict(schema_version=2, branch_frame=START, end_frame=240, trials=trials,
                milestones=milestones, references={}, continuations=[], trace_windows=[trace],
                limits=dict(max_episodes=len(trials) + 1,
                            max_emulated_frames=START + (len(trials) + 2) * (240 - START)))


def verified(result, captured):
    native = OUT / "native-001"
    manifest = json.loads((native / "run.json").read_text())
    assert manifest["status"] == "complete" and manifest["counters"]["control_replays"] == 1
    assert manifest["config"] == replay_job(result)
    movie = Path(__file__).with_name("candidates") / "equal-opening.fm2"
    assert manifest["candidate_sha256"]["opening-1.fm2"] == drive.physics.digest(movie)
    trace = native / "trace.csv"
    assert manifest["outputs_sha256"]["trace.csv"] == drive.physics.digest(trace)
    output = {int(row["frame"]): bytes.fromhex(row["ram_hex"]) for row in rows(trace)
              if row["episode_id"] == "opening-1"}
    for row in rows(trace):
        if row["episode_id"] == "baseline":
            assert bytes.fromhex(row["ram_hex"]) == captured[int(row["frame"])]
    pinned = OUT / "fceux-leading-001"
    report = json.loads((pinned / "validation.json").read_text())
    path = pinned / "trace.csv"
    tc = json.loads((ROOT / "toolchain.json").read_text())
    assert report["status"] == "complete" and report["trace_sha256"] == drive.physics.digest(path)
    assert report["hashes"]["movie"] == drive.physics.digest(movie)
    assert report["hashes"]["rom"] == tc["baseline"]["rom_file_sha256"]
    assert report["hashes"]["emulator"] == tc["fceux"]["binary_sha256"]
    match = {int(row["frame"]): bytes.fromhex(row["ram_hex"]) for row in rows(path)}
    assert match == output and list(match) == list(range(START, 241))
    actual = match[END]
    lead = next(row for row in result["leaders"] if row["different"])
    assert tuple(lead["motion"]) == drive.physics.ram_state(actual)
    assert tuple(lead["vertical"]) == drive.observed_vertical(actual)
    assert drive.physics.position(actual) / 16 == lead["x"]
    return dict(movie_sha256=drive.physics.digest(movie), trace_sha256=drive.physics.digest(path),
                full_ram_matches=len(match), x=lead["x"], y=actual[0xCE], speed=actual[0x57],
                stock_x=drive.physics.position(captured[END]) / 16, stock_y=captured[END][0xCE])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("check", "model", "replay", "report"))
    args = parser.parse_args()
    captured, trace_hash = control()
    if args.action == "check":
        print(f"Checked the pinned opening state and {END - START} full movement updates.")
        return
    path = OUT / "model.json"
    if args.action == "model":
        result = screen(captured, trace_hash)
        with path.open("x") as stream:
            json.dump(result, stream, indent=2)
            stream.write("\n")
        print({key: value for key, value in result.items() if key not in ("leaders", "layers")})
        return
    result = json.loads(path.read_text())
    assert result["reference_trace"] == trace_hash
    if args.action == "report":
        print(json.dumps(dict(**result, pinned=verified(result, captured)), indent=2))
        return
    job = replay_job(result)
    if job is None:
        return
    validate_config(job, h.read_movie(STOCK)[3])
    config = OUT / "native.json"
    with config.open("x") as stream:
        json.dump(job, stream, indent=2)
        stream.write("\n")
    subprocess.run([sys.executable, "scripts/try_inputs_v2.py", "--movie", str(STOCK),
                    "--config", str(config), "--out", str(OUT / "native-001")], cwd=ROOT, check=True)


if __name__ == "__main__":
    main()
