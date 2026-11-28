#!/usr/bin/env python3
"""Compare return jumps from observed Super Mario Bros. east-lip drops."""

import argparse
from itertools import product
import json
import subprocess
import sys

from drop import (BRANCH, COAST, FLOOR, HARNESS, LEFT, MOUTH, MOVIE, OUT, PINS, ROOT,
                  WATER, digest, edits, matches, observations, ram_state, remaining_motion, x_ticks)
from recover import advance, input_class, mask


SCOUT = OUT / "drop-001"
FIRST_LAUNCH, LAST_LAUNCH, END = 16528, 16533, 16723
LEFT_A, DOWN, LEFT_DOWN = ".L....BA", "..D.....", ".LD...B."
GROUND = tuple((raw, input_class(raw, True, True)) for raw in (*range(8), *range(64, 72)))
WEST, EAST = 3422 * 16, 3506 * 16 + 15
MAX_STEPS, MAX_STATES = 15_000_000, 150_000
SCOUT_TRACE_SHA = "48ef7fd6c647015d8c00fc753392abbb3a34b74ab8d03b161bb5609abce426a1"


def read_roots():
    path = SCOUT / "trace.csv"
    assert digest(path) == SCOUT_TRACE_SHA
    roots = {}
    selected = {"left-c16490x6-p16501", "left-c16491x4-p0", "left-c16490x2-p16502"}
    controls = {}
    conditions = {**FLOOR, **WATER}
    for label, frame, ram in observations(path):
        if label == "baseline" or not matches(ram, conditions):
            continue
        roots.setdefault(label, (frame, x_ticks(ram), ram_state(ram)))
        if label in selected:
            controls.setdefault(label, {})[frame] = ram
    assert len(roots) == 194
    matches_count = 0
    for frames in controls.values():
        for frame, ram in frames.items():
            if frame - 1 not in frames:
                continue
            old = frames[frame - 1]
            move = advance(ram_state(old), input_class(ram[0x6FC], True, True))
            assert move == ram_state(ram) and x_ticks(old) + move[0] == x_ticks(ram), frame
            matches_count += 1
    return roots, matches_count


def screen():
    roots, controls = read_roots()
    roots_by_frame = {}
    for label, (frame, x, movement) in roots.items():
        roots_by_frame.setdefault(frame, []).append((movement, x, label))
    active = {}
    steps, peak = 0, 0
    leaders = {}
    for frame in range(min(roots_by_frame), LAST_LAUNCH):
        for movement, x, label in roots_by_frame.get(frame, []):
            if movement not in active or x < active[movement][0]:
                active[movement] = x, label, b""
        if frame + 1 >= FIRST_LAUNCH:
            ranked = sorted((x + remaining_motion(move[0], frame), x, move, label, path)
                            for move, (x, label, path) in active.items() if move[0] <= -19)
            profiles = {}
            for projection, x, move, label, path in ranked:
                profiles.setdefault((move[0], move[3]), dict(
                    root=label, position_ticks=x, movement=list(move), history=list(path),
                    relaxed_deadline_ticks=projection))
            leaders[frame + 1] = list(profiles.values())[:4]
        if frame + 1 == LAST_LAUNCH:
            break
        following = {}
        relaxed = {speed: remaining_motion(speed, frame + 1) for speed in range(-40, 41)}
        for move, (x, label, path) in active.items():
            for raw, args in GROUND:
                after = advance(move, args)
                position = x + after[0]
                steps += 1
                if not WEST <= position <= EAST or position + relaxed[after[0]] > MOUTH + 8 * 16:
                    continue
                if after not in following or position < following[after][0]:
                    following[after] = position, label, path + bytes((raw,))
        active = following
        peak = max(peak, len(active))
        if steps > MAX_STEPS or peak > MAX_STATES:
            return dict(status="incomplete", roots=len(roots), model_updates=steps, peak=peak,
                        checked_movements=controls, incomplete_after=frame + 1)
    return dict(status="complete", roots=len(roots), model_updates=steps, peak=peak,
                checked_movements=controls, leaders=leaders)


def config(scout, report, roots):
    trials = []
    seen = set()
    for launch, entries in report["leaders"].items():
        launch = int(launch)
        for index, entry in enumerate(entries):
            root = entry["root"]
            start, _, _ = roots[root]
            prefix = [*scout[root][:start - BRANCH], *map(mask, entry["history"])]
            assert len(prefix) == launch - BRANCH - 1
            for hold, coast, down in product(range(4, 9), (False, True), (False, True)):
                suffix = [LEFT_A] * hold
                suffix.extend([COAST if coast else LEFT] * (16547 - launch + 1 - hold))
                suffix.append(DOWN if down else LEFT_DOWN)
                suffix.extend([DOWN, DOWN])
                pads = tuple(prefix + suffix)
                if pads in seen:
                    continue
                seen.add(pads)
                label = f"j{launch}-n{index}-h{hold}-c{int(coast)}-d{int(down)}"
                trials.append(dict(id=label, edits=edits(pads)))
    assert len(trials) <= 480
    castle = {"0x075f": 7, "0x075c": 3, "0x0770": 1, "0x0772": 3}
    latch = {**castle, **WATER, "0x074e": 3, "0x000e": 3, "0x006d": 13,
             "0x0086": {"min": 68, "max": 76}, "0x00ce": 80, "0x00b5": 1}
    ready = {**castle, **WATER, "0x074e": 0, "0x000e": 8, "0x006d": 0}
    return dict(schema_version=2, branch_frame=BRANCH, end_frame=END, trials=trials,
                milestones=[dict(id="water-pipe", kind="diagnostic", start_frame=16538,
                                 end_frame=16556, when=latch, previous={"0x000e": 8}),
                            dict(id="playable-water", kind="section", start_frame=16705,
                                 end_frame=END, when=ready)], references={}, continuations=[],
                trace_windows=[dict(start_frame=16527, end_frame=16550)],
                limits=dict(max_episodes=len(trials) + 1,
                            max_emulated_frames=BRANCH + (len(trials) + 2) * (END - BRANCH)))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("screen", "play"))
    action = parser.parse_args().action
    for path, expected in PINS.items():
        assert digest(path) == expected, path
    output = OUT / "return-screen.json"
    if action == "screen":
        result = screen()
        with output.open("x") as stream:
            stream.write(json.dumps(result, indent=2) + "\n")
        print(f"{result['status']}: {result['model_updates']} modeled ground updates")
        return
    from drop import schedules
    report = json.loads(output.read_text())
    assert report["status"] == "complete"
    roots, _ = read_roots()
    job = config(schedules(), report, roots)
    if not job["trials"]:
        print("No eligible ground pose for the defined return jumps.")
        return
    config_path = OUT / "return.json"
    with config_path.open("x") as stream:
        stream.write(json.dumps(job, indent=2) + "\n")
    command = [sys.executable, str(HARNESS), "--movie", str(MOVIE), "--config", str(config_path),
               "--out", str(OUT / "return-001"), "--timeout", "200"]
    subprocess.run(command, cwd=ROOT, check=True)


if __name__ == "__main__":
    main()
