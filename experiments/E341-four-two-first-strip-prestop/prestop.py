#!/usr/bin/env python3
"""Bound a first 4-2 strip handoff with an initial stopped side contact."""

from collections import Counter, defaultdict
import argparse
from functools import cache
from itertools import groupby, product, takewhile
import csv
import json
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "experiments/E329-four-two-west-brick-handoff"))
import handoff

FIRST, LAST = 6896, 6931
CAP, WALK_CAP = 40, 24
BRIDGE, PACE = 6982, 14586
MAX_ADVANCES, MAX_STATES = 60_000_000, 250_000
OUT = ROOT / "local/experiments/E341"
MOVIE = ROOT / "experiments/E218-four-two-first-strip-coast/candidates/west-camera-coast.fm2"
HARNESS = ROOT / "scripts/try_inputs_v2.py"
RB, LB, LRB, B = "R.....B.", ".L....B.", "RL....B.", "......B."


class ScreenLimit(Exception):
    pass


def profile(launch, held, speed_class):
    vertical = (112, *handoff.gravity.leap(speed_class)[1:])
    for frame in range(launch, LAST + 1):
        vertical = handoff.gravity.fall(vertical, frame < launch + held)
        yield frame, vertical[0], vertical[1] >= 0


def ranges(positions, maximum):
    previous = -1
    for start in positions:
        end = min(start + maximum, 799 * 16)
        yield from range(max(start, previous + 1), end + 1)
        previous = end


def impulse(x, speed, moving, hit):
    if hit == "deep":
        hit = "right" if moving == 1 else "left"
    if hit == "right" and speed >= 0:
        return x - 16, 0, True
    if hit == "left" and speed <= 0:
        return x + 16, 0, True
    return x, speed, False


@cache
def acceleration(speed, updates):
    return sum(min(40, max(0, speed) + 2 * step) for step in range(1, updates + 1))


def screen(tiles, origin, descending_only):
    counts = Counter()
    leading, passing, geometry = None, {}, set()

    def advance_count(number):
        if counts["advances"] + number > MAX_ADVANCES:
            raise ScreenLimit("advance limit")
        counts["advances"] += number

    @cache
    def probe(x_pixel, y, falling):
        return handoff.probe(tiles, x_pixel * 16, y, falling)

    @cache
    def precontact(positions, y, falling, cap):
        following, stopped = [], []
        for x in ranges(positions, cap):
            hit = probe(x // 16, y, falling)
            if hit in ("air", "left"):
                following.append(x)
            elif hit == "right":
                stopped.append(x)
            advance_count(1)
        return tuple(following), tuple(stopped)

    def after_side(starts, arc):
        live = {(x - 16, 0, 1, False): 0 for x in starts}
        terminal = []
        last_deep = max(index for index, (y, falling) in enumerate(arc, 1)
                        if 53 <= y <= 63 and falling)
        for frame, (y, falling) in enumerate(arc, 1):
            if falling and y > 71:
                for (at, speed, moving, inward), last in live.items():
                    coast = max(0, last + 15 - frame + 1)
                    held_x = at + acceleration(speed, coast)
                    if inward:
                        terminal.append((held_x, frame - 1, at, speed, last))
                break
            following = {}
            for (at, speed, moving, inward), last in live.items():
                for next_speed in range(max(-WALK_CAP, speed - 2), min(WALK_CAP, speed + 2) + 1):
                    next_moving = (1 if next_speed > 0 else 2) if next_speed else moving
                    next_x = at + next_speed
                    advance_count(1)
                    if not 776 * 16 <= next_x < 816 * 16:
                        continue
                    hit = probe(next_x // 16, y, falling)
                    if hit in ("head", "foot"):
                        continue
                    next_x, next_speed, stopped = impulse(next_x, next_speed, next_moving, hit)
                    after_inward = inward or (hit == "deep" and stopped and next_moving == 2)
                    if not after_inward and (frame >= last_deep or
                                             next_x + WALK_CAP * (last_deep - frame) < 788 * 16):
                        continue
                    state = next_x, next_speed, next_moving, after_inward
                    following[state] = max(following.get(state, 0), frame if stopped else last)
            counts["peak"] = max(counts["peak"], len(following))
            if len(following) > MAX_STATES:
                raise ScreenLimit("layer limit")
            live = following
            if not live:
                break
        return terminal

    # Multiple launch timings and A lengths can have the same remaining geometry.
    # Cache by relative date, collision inputs and the complete sampled arc.
    after_side = cache(after_side)
    def report(interrupted=None):
        return dict(**counts, side_stops=len(geometry), interrupted=interrupted,
                    best=leading[1] if leading else None,
                    passing=sorted((item[1] for item in passing.values()),
                                   key=lambda item: (-item["relaxed_gap"], -item["relaxed_bridge_x"])))

    for speed_class in (25, 16, 0):
        cap = CAP if speed_class == 25 else WALK_CAP
        for launch in range(6897, 6904):
            start = tuple(range(origin, min(handoff.GROUND, origin + CAP * (launch - FIRST - 1)) + 1))
            profiles = {}
            for held in range(1, 33):
                arc = tuple(profile(launch, held, speed_class))
                profiles.setdefault(arc, []).append(held)
            counts["profiles"] += len(profiles)
            for arc, holds in profiles.items():
                positions = start
                for index, (frame, y, falling) in enumerate(arc):
                    if not positions or falling and y > 63:
                        break
                    try:
                        positions, stops = precontact(positions, y, falling, cap)
                    except ScreenLimit as error:
                        return report(dict(reason=str(error), cache=speed_class, launch=launch,
                                           holds=holds, frame=frame))
                    if descending_only and not falling:
                        continue
                    remaining = arc[index + 1:]
                    deep_rows = sum(53 <= fy <= 63 and down for _, fy, down in remaining)
                    if not deep_rows:
                        continue
                    banks = defaultdict(list)
                    for x in stops:
                        camera = x // 16 - 112
                        geometry.add((frame, x, camera, y))
                        if falling and x // 16 == 787 and deep_rows <= 8:
                            # From X786.9375 or less and raw zero, a one-pixel
                            # step cannot cross X787 without taking another
                            # right-side stop, until the deep-foot band ends.
                            counts["short_descending_rejections"] += 1
                            continue
                        banks[camera].append(x)
                    for camera, xs in banks.items():
                        before_exit = tuple(takewhile(lambda row: not row[2] or row[1] <= 71, remaining))
                        if len(before_exit) == len(remaining):
                            continue
                        samples = tuple((y, falling) for _, y, falling in remaining[:len(before_exit) + 1])
                        try:
                            terminals = after_side(tuple(xs), samples)
                        except ScreenLimit as error:
                            return report(dict(reason=str(error), cache=speed_class, launch=launch,
                                               holds=holds, frame=frame, camera=camera))
                        for held_x, elapsed, final_x, speed, last_elapsed in terminals:
                            gap = held_x - camera * 16
                            final_frame = frame + elapsed
                            pace = final_x + acceleration(speed, BRIDGE - final_frame)
                            counts["inward_terminal"] += 1
                            result = dict(launch=launch, holds=holds, cache=speed_class, stop=frame,
                                          stop_x_range=[xs[0] / 16, xs[-1] / 16], stop_y=y,
                                          camera=camera, final_check=final_frame,
                                          final_x=final_x / 16, speed=speed, last_contact=frame + last_elapsed,
                                          relaxed_gap=gap / 16, relaxed_bridge_x=pace / 16)
                            rank = gap, pace
                            if leading is None or rank > leading[0]:
                                leading = rank, result
                            if gap >= 132 * 16 and pace >= PACE:
                                key = launch, holds[0], speed_class
                                if key not in passing or rank > passing[key][0]:
                                    passing[key] = rank, result
    return report()


def scout(screen_result):
    passing = screen_result["screen"]["passing"][:4]
    trials, seen = [], set()
    for row in passing:
        launch, stop, last = (row[name] for name in ("launch", "stop", "last_contact"))
        preps = [(None, RB)]
        preps.extend((date, pad) for date, pad in product((launch - 2, launch - 1), (LB, LRB))
                     if date > FIRST)
        brakes = [(None, 0)]
        brakes.extend(product(range(max(launch, stop - 4), stop + 1), range(1, 7)))
        for (prep, prep_pad), (brake, brake_length) in product(preps, brakes):
            masks = dict.fromkeys(range(FIRST + 1, BRIDGE + 1), RB)
            if prep is not None:
                masks[prep] = prep_pad
            if brake is not None:
                for frame in range(brake, min(stop + 1, brake + brake_length)):
                    masks[frame] = LB
            masks[stop + 1] = LB
            for frame in range(stop + 2, last + 1):
                masks[frame] = B
            for frame in (*range(launch, launch + row["holds"][0]), 6944):
                masks[frame] = masks[frame][:-1] + "A"
            signature = tuple(masks.values())
            if signature in seen:
                continue
            seen.add(signature)
            edits = []
            frame = FIRST + 1
            for buttons, group in groupby(signature):
                length = sum(1 for _ in group)
                edits.append(dict(frame=frame, length=length, buttons=buttons))
                frame += length
            trials.append(dict(id=f"prestop-{len(trials):03}", edits=edits))
    if not trials:
        return {"trials": 0}
    bound = FIRST + (len(trials) + 2) * (BRIDGE - FIRST)
    assert len(trials) <= 640 and bound <= 80_000
    job = dict(schema_version=2, branch_frame=FIRST, end_frame=BRIDGE, trials=trials,
               references={}, continuations=[],
               milestones=[dict(id="bridge", kind="diagnostic", start_frame=BRIDGE, end_frame=BRIDGE,
                                when={"0x000e": 8, "0x0750": 47, "0x0751": 0, "0x00b5": 1})],
               trace_windows=[dict(start_frame=FIRST, end_frame=BRIDGE)],
               limits=dict(max_episodes=len(trials) + 1, max_emulated_frames=bound))
    job_path = OUT / "scout.json"
    job_path.write_text(json.dumps(job, indent=2) + "\n")
    run = OUT / "scout-001"
    subprocess.run([sys.executable, "-B", str(HARNESS), "--movie", str(MOVIE), "--config", str(job_path),
                    "--out", str(run), "--timeout", "180"], cwd=ROOT, check=True)
    receipt = json.loads((run / "run.json").read_text())
    trace = run / "trace.csv"
    assert receipt["outputs_sha256"][trace.name] == handoff.carry.digest(trace)
    choices = []
    with trace.open(newline="") as stream:
        for observation in csv.DictReader(stream):
            if int(observation["frame"]) != BRIDGE:
                continue
            ram = bytes.fromhex(observation["ram_hex"])
            if (ram[0x0e], ram[0x75f], ram[0x75c], ram[0x750], ram[0x751]) != (8, 3, 1, 47, 0):
                continue
            x = handoff.carry.x16(ram)
            camera = handoff.carry.camera(ram)
            choices.append(dict(episode=observation["episode_id"], x=x / 16, camera=camera,
                                gap=x // 16 - camera, speed=handoff.carry.signed(ram[0x57])))
    ranked = sorted(choices, key=lambda entry: (-entry["gap"], -entry["x"]))
    return dict(trials=len(trials), counters=receipt["counters"], trace_sha256=receipt["outputs_sha256"][trace.name],
                qualifying=[row for row in ranked if row["gap"] >= 132 and row["x"] * 16 >= PACE],
                strongest=ranked[:8])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--descending", action="store_true", help="only compare first stops during descent")
    parser.add_argument("--scout", action="store_true", help="replay qualifying model families")
    args = parser.parse_args()
    if args.scout:
        print(json.dumps(scout(json.loads((OUT / "screen.json").read_text())), indent=2))
        return
    tiles, origin, controls = handoff.controls()
    assert impulse(793 * 16 + 15, 40, 1, "deep") == (792 * 16 + 15, 0, True)
    assert impulse(792 * 16 + 14, -1, 2, "deep") == (793 * 16 + 14, 0, True)
    for name, control in controls.items():
        arc = tuple((frame, state[0], state[1] >= 0) for frame, state in
                    handoff.arc(control["launch"], 11, handoff.LAST))
        assert tuple(row for row in profile(control["launch"], 11, 25) if row[0] <= handoff.LAST) == arc, name
    print(json.dumps(dict(controls=controls, descending_only=args.descending,
                          screen=screen(tiles, origin, args.descending)), indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
