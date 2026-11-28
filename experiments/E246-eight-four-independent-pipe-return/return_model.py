#!/usr/bin/env python3
"""Compare independent controller steering on the stock 8-4 return."""

import argparse
from collections import defaultdict
from functools import cache
import importlib.util
import json
from pathlib import Path
import sys


ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "local/experiments/E246"
sys.path[:0] = [str(ROOT / "experiments/E245-eight-four-early-return-floor"),
                str(ROOT / "experiments/E129-eight-four-raised-side-clearance")]
import return_floor as scout

spec = importlib.util.spec_from_file_location(
    "raised_wall", ROOT / "experiments/E155-eight-four-wall-contact-model/screen.py")
wall = importlib.util.module_from_spec(spec)
spec.loader.exec_module(wall)

DEADLINE = 16548
CUT = 3406 * 16 + 8
GROUND = (0, 1, 2, 3, 64, 65, 66, 67)
DOWN = (4, 68)
AIR_DOWN = (4, 5, 6, 7, 68, 69, 70, 71)
CAP_ADVANCES, CAP_STATES = 6_000_000, 260_000


def ground_tile(x, y):
    if 3392 <= x < 3424 and 112 <= y < 160:
        index = int(x >= 3408)
        return (0x10 if y < 128 else 0x14) + index
    return 0x62 if 32 <= y < 48 or 160 <= y < 240 else 0


def verify_tiles(ram):
    # The ceiling/floor and mouth are the portions read by the modeled probes.
    for col in range(211, 219):
        base = (0x500 if col % 32 < 16 else 0x5D0) + col % 16
        for y in range(32, 176, 16):
            expected = ground_tile(col * 16, y)
            actual = ram[base + y - 32]
            if y >= 128 and col in (212, 213):
                assert bool(actual) == bool(expected)
            else:
                assert actual == expected, (col, y, actual, expected)


def step(old, pad):
    x, y, motion, state, vy, force, fraction, gravity, fall, previous_a, sides = old
    ground = state == 0
    held = bool(pad & 128)
    launch = ground and held and not previous_a
    if launch:
        state = 1
        vy, gravity, fall = (-5, 40, 144) if motion[2] >= 25 else (
            (-4, 30, 96) if motion[2] >= 16 else (-4, 32, 112))
        force = fraction = 0
    args = wall.horizontal.input_class(pad, ground, ground and not launch)
    motion = wall.horizontal_move(motion, args, sides)
    x += motion[0]
    if ground and not launch:
        state = 2
    else:
        if state == 2 or vy >= 0 or not (launch or previous_a and held):
            gravity = fall
        carry, fraction = divmod(fraction + force, 256)
        y += vy + carry
        carry, force = divmod(force + gravity, 256)
        vy += carry
        if vy >= 4 and force >= 128:
            vy, force = 4, 0

    px = x // 16
    if 16 <= y < 207 and vy < 0 and y % 16 >= 4 and ground_tile(px + 8, y + 18):
        vy = 1
    foot_left, foot_right = (ground_tile(px + offset, y + 32) for offset in (3, 12))
    deep_foot = vy >= 0 and bool(foot_left or foot_right) and y % 16 >= 5
    down = bool(pad & 4 and (not ground or not pad & 3))
    pipe = False
    if vy >= 0 and (foot_left or foot_right) and not deep_foot:
        pipe = down and (foot_left, foot_right) == (0x10, 0x11)
        y &= 240
        state = vy = force = 0

    direction = 0
    if deep_foot:
        direction = motion[4]
    elif 8 <= y < 207:
        if ground_tile(px + 2, y + 24):
            direction = 2
        elif ground_tile(px + 13, y + 24):
            direction = 1
    if direction == 1 and motion[0] >= 0:
        x -= 16
        motion = (0, *motion[1:])
    elif direction == 2 and motion[0] <= 0:
        x += 16
        motion = (0, *motion[1:])
    return wall.Pose(x, y, motion, state, vy, force, fraction, gravity, fall, held, 3 ^ direction), pipe, down


def validate(capture, archived):
    for frame in range(16524, 16549):
        verify_tiles(capture[frame])
    checked = 0
    for start, end, samples in ((16524, 16549, capture), (16547, 16549, archived)):
        for frame in range(start + 1, end + 1):
            expected, pipe, down = step(wall.observed(samples[frame - 1]), samples[frame][0x6FC])
            assert expected == wall.observed(samples[frame]), (frame, expected, wall.observed(samples[frame]))
            assert pipe == (samples[frame][0x0E] == 3) and down == bool(samples[frame][0x0B] & 4)
            checked += 1
    return checked


def independent_capture():
    folder = scout.OUT / "fceux-return-001"
    path = folder / "trace.csv"
    report = json.loads((folder / "validation.json").read_text())
    verified = json.loads((scout.ROOT / "experiments/E245-eight-four-early-return-floor/evidence.json").read_text())
    source = verified["verified"]["return_movie"]
    assert report["status"] == "complete" and scout.digest(path) == source["trace_sha256"]
    assert report["hashes"]["movie"] == source["movie_sha256"]
    return {int(row["frame"]): bytes.fromhex(row["ram_hex"]) for row in scout.read_rows(path)}


def roots(capture):
    archive = defaultdict(dict)
    for arm in ("1", "2", "ground"):
        for row in scout.records(f"scout-{arm}", "trace.csv"):
            frame = int(row["frame"])
            if row["episode_id"] == "baseline" or frame > 16532:
                continue
            ram = bytes.fromhex(row["ram_hex"])
            if (ram[0x0E], ram[0x1D], ram[0xCE], ram[0x750], ram[0x751]) != (8, 0, 128, 2, 0):
                continue
            pose = wall.observed(ram)
            if 3426 * 16 <= pose.x < 3469 * 16:
                verify_tiles(ram)
                archive[frame].setdefault(pose, row["episode_id"])
    return [("e241-air", 16530, {wall.observed(capture[16530]): "baseline"})] + [
        ("e245-floor", frame, entries) for frame, entries in sorted(archive.items())]


@cache
def west_bound(speed, length):
    if not length:
        return 0
    if speed > 24:
        next_speed = min(24, speed - 2)
    elif speed >= 0:
        next_speed = min(-2, speed - 2)
    else:
        next_speed = max(-40, speed - 2)
    return min(next_speed + west_bound(next_speed, length - 1), -16 + west_bound(0, length - 1))


def controls(pose, jumped):
    options = GROUND if pose.state == 0 else range(4)
    yield from options
    fresh = not jumped and pose.state == 0 and pose.y == 128 and not pose.previous_a
    holding = pose.state == 1 and pose.previous_a and pose.vy < 0 and pose.gravity != pose.fall
    if fresh or holding:
        yield from (raw | 128 for raw in options)


def screen(group):
    label, start, roots_at_start = group
    active = {(pose, False): (name, b"") for pose, name in roots_at_start.items()
              if pose.x + west_bound(pose.motion[0], DEADLINE - start) <= CUT}
    keep, advances, peak, reached = len(active), 0, len(active), start
    best, latches = {}, {}
    for frame in range(start + 1, DEADLINE + 1):
        following = {}
        for (pose, jumped), (name, pads) in active.items():
            if pose.x + west_bound(pose.motion[0], 1) <= CUT:
                for raw in AIR_DOWN if pose.state else DOWN:
                    after, pipe, down = step(pose, raw)
                    advances += 1
                    if pipe or (frame == DEADLINE and down and after.y == 80 and after.state == 0 and after.x <= CUT):
                        destinations = latches if pipe else best
                        key = (frame, after.x, after.motion, after.sides)
                        destinations.setdefault(key, (name, pads + bytes((raw,)), after))
            if frame < DEADLINE:
                for raw in controls(pose, jumped):
                    after, _, _ = step(pose, raw)
                    advances += 1
                    if after.x + west_bound(after.motion[0], DEADLINE - frame) <= CUT and 0 <= after.y < 144:
                        launch = pose.state == 0 and not pose.previous_a and bool(raw & 128)
                        following.setdefault((after, jumped or launch), (name, pads + bytes((raw,))))
            if advances >= CAP_ADVANCES or len(following) > CAP_STATES:
                break
        if advances >= CAP_ADVANCES or len(following) > CAP_STATES:
            break
        active = following
        reached, peak = frame, max(peak, len(active))

    winners = {}
    for pipe, results in ((True, latches), (False, best)):
        for (frame, x, _, _), (name, pads, pose) in sorted(results.items()):
            key = frame, x, pose.motion[0]
            winners.setdefault(key, dict(seed=name, start=start, frame=frame, x=x / 16,
                                         y=pose.y, speed=pose.motion[0], pipe=pipe, pads=list(pads)))
            if len(winners) == 4:
                break
        if len(winners) == 4:
            break
    return dict(label=label, start=start, roots=len(roots_at_start), kept=keep, advances=advances,
                peak=peak, last_frame=reached, complete=reached == DEADLINE,
                modeled_latches=len(latches), leaders=list(winners.values()))


def candidates(result):
    presets = dict(path for arm in ("1", "2", "ground") for path in scout.scout_inputs(arm))
    leaders = [leader for group in result["groups"] for leader in group["leaders"]]
    ranked = sorted(leaders, key=lambda row: (not row["pipe"], row["frame"], row["x"], row["start"]))
    trials, seen = [], set()
    for row in ranked:
        prefix = presets.get(row["seed"], {})
        path = {frame: raw for frame, raw in prefix.items() if frame <= row["start"]}
        path.update(enumerate(row["pads"], row["start"] + 1))
        path.update(dict.fromkeys(range(row["frame"] + 1, 16551), 4))
        key = tuple(sorted(path.items()))
        if key not in seen:
            seen.add(key)
            trials.append((f"candidate-{len(trials) + 1}", path))
        if len(trials) == 8:
            break
    return trials


def replay_rows(output, name):
    native = output / "native-001"
    report = json.loads((native / "run.json").read_text())
    assert report["status"] == "complete" and report["counters"]["control_replays"] == 1
    path = native / name
    assert report["outputs_sha256"][name] == scout.digest(path)
    return scout.read_rows(path)


def verified_witness(output, movie, trial):
    native = json.loads((output / "native-001/run.json").read_text())
    movie_hash = scout.digest(movie)
    assert native["candidate_sha256"][f"{trial}.fm2"] == movie_hash
    pinned = output / "fceux-leading-001"
    manifest = json.loads((pinned / "validation.json").read_text())
    path = pinned / "trace.csv"
    runtime = json.loads((ROOT / "toolchain.json").read_text())
    assert manifest["status"] == "complete" and manifest["trace_sha256"] == scout.digest(path)
    assert manifest["hashes"]["movie"] == movie_hash
    assert manifest["hashes"]["rom"] == runtime["baseline"]["rom_file_sha256"]
    assert manifest["hashes"]["emulator"] == runtime["fceux"]["binary_sha256"]
    observed = {int(row["frame"]): row["ram_hex"] for row in scout.read_rows(path)}
    overlap = {}
    for name in ("trace.csv", "milestones.csv"):
        rows = [row for row in replay_rows(output, name) if row["episode_id"] == trial]
        assert rows and all(observed[int(row["frame"])] == row["ram_hex"] for row in rows)
        overlap[name] = [int(row["frame"]) for row in rows]
    return dict(movie_sha256=movie_hash, trace_sha256=scout.digest(path), matched=overlap)


def final_timing(movie_hash):
    folder = OUT / "finish-001"
    manifest = json.loads((folder / "measurement.json").read_text())
    trace = folder / "trace.csv"
    runtime = json.loads((ROOT / "toolchain.json").read_text())
    assert manifest["status"] == "complete" and manifest["trace_sha256"] == scout.digest(trace)
    assert manifest["hashes"]["movie"] == movie_hash
    assert manifest["hashes"]["rom"] == runtime["baseline"]["rom_file_sha256"]
    assert manifest["hashes"]["emulator"] == runtime["fceux"]["binary_sha256"]
    baseline = ROOT / "local/experiments/E001/calibration-001/baseline-a"
    same = all(scout.digest(folder / f"frame-{f}.png") == scout.digest(baseline / f"frame-{f}.png")
               for f in (17867, 17868, 17869))
    return dict(displayed=manifest["published_convention_frame"], water=manifest["underwater_ready_frame"],
                events=manifest["events"], full_completion=manifest["full_completion"],
                finish_images_match=same, trace_sha256=scout.digest(trace))


def report(result):
    movie = Path(__file__).with_name("candidates") / "independent-return.fm2"
    witnesses = verified_witness(OUT, movie, "candidate-1")
    entries = [(row["episode_id"], row["milestone_id"], int(row["frame"]))
               for row in replay_rows(OUT, "milestones.csv")]
    deadline = [scout.point(row) for row in replay_rows(OUT, "trace.csv")
                if int(row["frame"]) == DEADLINE]
    return dict(**result, actual=dict(entries=entries, deadline=deadline, verified=witnesses,
                                       full=final_timing(witnesses["movie_sha256"])))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("check", "screen", "replay", "report"))
    args = parser.parse_args()
    capture = scout.control()
    checked = validate(capture, independent_capture())
    groups = roots(capture)
    if args.action == "check":
        print(f"Checked {checked} movement updates and {sum(len(r) for _, _, r in groups)} distinct roots.")
        return
    path = OUT / "model.json"
    if args.action == "screen":
        OUT.mkdir(parents=True, exist_ok=True)
        results = []
        for group in groups:
            result = screen(group)
            print({k: v for k, v in result.items() if k != "leaders"}, flush=True)
            results.append(result)
        with path.open("x") as target:
            json.dump(dict(checked_updates=checked, groups=results), target, indent=2)
            target.write("\n")
        return
    result = json.loads(path.read_text())
    assert result["checked_updates"] == checked
    if args.action == "report":
        print(json.dumps(report(result), indent=2))
        return
    trials = candidates(result)
    if trials:
        scout.OUT = OUT
        scout.run("native", scout.config(trials, False))
    else:
        print("No modeled controller history reached the retained deadline comparison point.")


if __name__ == "__main__":
    main()
