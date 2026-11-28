#!/usr/bin/env python3
"""Search earlier preparation for the stock SMB water-pipe return."""

import argparse
import json
from pathlib import Path
import sys


ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "experiments/E246-eight-four-independent-pipe-return"))
import return_model as water
from recover import scroll


OUT = ROOT / "local/experiments/E247"
STOCK = ROOT / "movies/reference/happylee-smb-warps-1715M.fm2"
START, READY, CAMERA = 16501, 16530, 3345
SWEEP = (16509, 16510)
CUT = 3452 * 16
CAP_WORK, CAP_ACTIVE = 20_000_000, 400_000
INPUTS = "RLDUTSBA"


def shifted_inputs():
    toolchain = json.loads((ROOT / "toolchain.json").read_text())
    assert water.scout.digest(STOCK) == toolchain["baseline"]["movie_sha256"]
    rows = [row.split("|")[2] for row in STOCK.read_text().splitlines() if row.startswith("|")]
    return {frame: sum(1 << i for i, button in enumerate(rows[frame]) if button == INPUTS[i])
            for frame in range(READY + 1, 16549)}


def checks():
    rows = water.scout.control()
    water.validate(rows, water.independent_capture())
    for frame in range(START + 1, 16532):
        before, after = rows[frame - 1], rows[frame]
        prev, current = water.wall.observed(before), water.wall.observed(after)
        moved, pipe, _ = water.step(prev, after[0x6FC])
        assert moved == current and not pipe, (frame, moved, current)
        camera = water.scout.camera_x(before)
        assert scroll(camera, prev.x, current.x) == water.scout.camera_x(after)
    assert rows[16511][0x1D] == 1 and rows[16530][0x1D] != 0 and rows[16531][0x1D] == 0
    assert rows[16510][0x700] < 16
    return water.wall.observed(rows[START]), water.scout.camera_x(rows[START])


def retain(candidates, pose, camera, name):
    original = candidates.get(pose)
    if original is None or original[0] < camera:
        candidates[pose] = camera, name


def projected_west(raw, airborne, ground):
    distance = 0
    for _ in range(airborne):
        raw = max(-24, raw - 2)
        distance += raw
    return distance + water.west_bound(raw, ground)


def fixed_return(x, motion, pads):
    pose = water.wall.Pose(x, 128, motion, 0, 0, 0, 0, 112, 112, False, 3)
    used = 0
    for frame, raw in pads.items():
        pose, latches, _ = water.step(pose, raw)
        used += 1
        if latches:
            return dict(frame=frame, x=pose.x / 16, y=pose.y, latch=True), used
    return dict(frame=water.DEADLINE, x=pose.x / 16, y=pose.y, latch=False), used


def ready_rows(frontier, shifted, available):
    candidates, used = [], 0
    for (x, motion), (camera, path) in sorted(frontier.items()):
        if camera < CAMERA:
            continue
        if used + len(shifted) > available:
            break
        takeoff, cost = fixed_return(x, motion, shifted)
        used += cost
        candidates.append(dict(x=x / 16, raw=motion[0], force=motion[1], cache=motion[2],
                               facing=motion[3], moving=motion[4], running=motion[5], timer=motion[6],
                               projected=takeoff, pads=list(path)))
    return candidates, used


def group(start, camera, launch, shifted, *, first=START, hold=1, flight=20,
          cache_range=range(16), cut=CUT):
    floor_on = launch + flight
    frontier = {(start.x, start.motion): (camera, b"")}
    advances, peak, last = 0, 1, first
    for frame in range(first + 1, READY + 1):
        ground = frame < launch or frame > floor_on
        options = water.GROUND if ground else range(4)
        choices = [(raw, water.wall.horizontal.input_class(raw, ground, ground)) for raw in options]
        following = {}
        for (x, motion), (view, pads) in frontier.items():
            if frame == launch and motion[2] not in cache_range:
                continue
            for raw, args in choices:
                moved = water.wall.horizontal.step(motion, *args)
                pos = x + moved[0]
                advances += 1
                if not 3426 * 16 <= pos < 3490 * 16:
                    continue
                if frame >= launch:
                    flights_left = max(0, floor_on - frame)
                    land_moves = READY - max(frame, floor_on)
                    if pos + projected_west(moved[0], flights_left, land_moves) > cut:
                        continue
                next_view = min(CAMERA, scroll(view, x, pos))
                raw_input = raw | (128 if launch <= frame < launch + hold else 0)
                retain(following, (pos, moved), next_view, pads + bytes((raw_input,)))
            if advances >= CAP_WORK or len(following) > CAP_ACTIVE:
                break
        if advances >= CAP_WORK or len(following) > CAP_ACTIVE:
            break
        frontier = following
        last = frame
        peak = max(peak, len(frontier))

    if last < READY:
        return dict(launch=launch, floor=floor_on, advances=advances, peak=peak,
                    last=last, complete=False, leaders=[])
    loaded = sum(camera == CAMERA for camera, _ in frontier.values())
    candidates, used = ready_rows(frontier, shifted, CAP_WORK - advances)
    west = lambda row: (row["x"], row["raw"], row["force"])
    fast = lambda row: (row["raw"], row["x"], row["force"])
    projected = lambda row: (not row["projected"]["latch"], row["projected"]["frame"],
                             row["projected"]["y"] != 80, row["projected"]["x"], row["x"])
    leaders = {}
    for order in (projected, west, fast):
        for row in sorted(candidates, key=order)[:3]:
            key = row["x"], row["raw"], row["force"], row["facing"]
            if len(leaders) < 8:
                leaders.setdefault(key, row)
    return dict(launch=launch, floor=floor_on, advances=advances + used, peak=peak,
                last=last, complete=loaded == len(candidates), loaded=loaded,
                evaluated=len(candidates), under_x3447=sum(row["x"] <= 3447 for row in candidates),
                ready_running=sum(row["raw"] <= -24 and row["x"] <= 3447 for row in candidates),
                qualifying=sum(row["projected"]["latch"] for row in candidates), leaders=list(leaders.values()))


def native_config(result, shifted):
    plans, mapping = [], {}
    for arm in result["groups"]:
        for index, row in enumerate(arm["leaders"], 1):
            name = f"j{arm['launch']}-r{index}"
            path = dict(enumerate(row["pads"], START + 1))
            path.update(shifted)
            path.update(dict.fromkeys((16549, 16550), 4))
            plans.append((name, path))
            mapping[name] = row
    job = water.scout.config(plans, False)
    job["trace_windows"].insert(0, dict(start_frame=16527, end_frame=16533))
    job["milestones"].insert(0, water.scout.marker("selected-water", 16502, 16531, {
        **water.scout.CASTLE, "0x000e": 8}))
    return job, mapping


def report(result, shifted):
    _, mapping = native_config(result, shifted)
    actual = []
    for row in water.replay_rows(OUT, "trace.csv"):
        name = row["episode_id"]
        if name not in mapping or int(row["frame"]) not in (READY, water.DEADLINE):
            continue
        point = water.scout.point(row)
        expected = mapping[name]
        if point["frame"] == READY:
            assert (point["state"], point["y"], point["destination"]) == (0, 128, [2, 0])
            assert (point["x"], point["speed"], point["force"], point["facing"]) == (
                expected["x"], expected["raw"], expected["force"], expected["facing"])
        else:
            assert (point["x"], point["y"]) == (expected["projected"]["x"], expected["projected"]["y"])
        actual.append(point)
    assert len(actual) == len(mapping) * 2
    milestones = [(row["episode_id"], row["milestone_id"], int(row["frame"]))
                  for row in water.replay_rows(OUT, "milestones.csv")]
    witness = Path(__file__).with_name("candidates") / "earlier-fast-floor.fm2"
    verified = water.verified_witness(OUT, witness, "j16509-r1")
    return dict(**result, actual=actual, milestones=milestones, verified=verified)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("check", "screen", "replay", "report"))
    args = parser.parse_args()
    start, camera = checks()
    shifted = shifted_inputs()
    assert shifted[16531] == 66 and shifted[16532] == 1 and shifted[16533] == 130 and shifted[16548] == 4
    if args.action == "check":
        print("Checked 30 turn and camera updates and the shifted R000 controller rows.")
        return
    OUT.mkdir(parents=True, exist_ok=True)
    model = OUT / "model.json"
    if args.action == "screen":
        arms = []
        for launch in SWEEP:
            arm = group(start, camera, launch, shifted)
            print({key: value for key, value in arm.items() if key != "leaders"}, flush=True)
            arms.append(arm)
        with model.open("x") as path:
            json.dump(dict(groups=arms, checked_updates=30, original_movie=water.scout.MOVIE_SHA), path, indent=2)
            path.write("\n")
        return
    result = json.loads(model.read_text())
    if args.action == "report":
        print(json.dumps(report(result, shifted), indent=2))
        return
    job, _ = native_config(result, shifted)
    if job["trials"]:
        water.scout.OUT = OUT
        water.scout.run("native", job)
    else:
        print("No loaded modeled floor passed the comparison cut.")


if __name__ == "__main__":
    main()
