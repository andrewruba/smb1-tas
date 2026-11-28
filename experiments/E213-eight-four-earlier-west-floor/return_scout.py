#!/usr/bin/env python3
"""Screen stock NES ground inputs and test return jumps from the measured east floor."""

import argparse
from itertools import product
import json

from scout import (BRANCH, COAST, HARNESS, OUT, PARENT, PARENT_HASH, WATER, camera_x,
                   configuration, digest, east_plans, event, h, native_file, play, read_rows,
                   remaining_motion, validate_config, west_leaders, west_plans, x_ticks)
from recover import advance, input_class, mask, ram_state


FIRST, LAST, END = 16525, 16534, 16723
PROBE = 16518
WEST, EAST, MOUTH = 3422 * 16, 3506 * 16 + 15, 3404 * 16 + 15
MAX_STEPS, MAX_STATES = 15_000_000, 150_000
EAST_TRACE = "598f15506ca2b53a01c31fa53474720b0c2899c3f63515f4fa11560f92461411"
EARLIEST = "r1-j16461-a15-f1-c1-b16500"
LEADER = "r1-j16461-a15-f1-c1-b16494"
LEFT, LEFT_A, DOWN, LEFT_DOWN = ".L....B.", ".L....BA", "..D.....", ".LD...B."
GROUND = tuple((raw, input_class(raw, True, True)) for raw in (*range(16), *range(64, 80)))


def on_loaded_floor(ram):
    return (ram[0x0E], ram[0x1D], ram[0xCE], ram[0x750], ram[0x751], ram[0x490],
            ram[0x785], ram[0x723]) == (8, 0, 128, 2, 0, 255, 0, 0) and (
        WEST <= x_ticks(ram) <= EAST and camera_x(ram) >= 3345
    )


def archived_roots():
    path = native_file("east", "trace.csv")
    assert digest(path) == EAST_TRACE
    grouped = {}
    for row in read_rows(path):
        frame, label = int(row["frame"]), row["episode_id"]
        if label == "baseline" or not 16500 <= frame <= PROBE:
            continue
        ram = bytes.fromhex(row["ram_hex"])
        if on_loaded_floor(ram):
            grouped.setdefault(label, {})[frame] = ram
    checked = 0
    for label, beginning in ((EARLIEST, 16503), (LEADER, 16508)):
        observations = grouped[label]
        assert min(observations) == beginning
        for frame in range(beginning + 1, PROBE + 1):
            before, after = observations[frame - 1], observations[frame]
            move = advance(ram_state(before), input_class(after[0x6FC], True, True))
            assert move == ram_state(after) and x_ticks(before) + move[0] == x_ticks(after), (label, frame)
            checked += 1
    assert x_ticks(grouped[LEADER][16508]) == 3457 * 16 + 3
    assert ram_state(grouped[LEADER][16508])[:2] == (14, 108)
    assert checked == 25

    profiles = {}
    ranked = []
    for label, observations in grouped.items():
        ram = observations[PROBE]
        x, move = x_ticks(ram), ram_state(ram)
        ranked.append((x + remaining_motion(move[0], PROBE), x, label, move))
    for _, _, label, move in sorted(ranked):
        profiles.setdefault((move[0], move[3]), label)
    selected = dict.fromkeys((LEADER, EARLIEST, *list(profiles.values())[:6]))
    roots = {}
    for label in selected:
        observations = grouped[label]
        for frame in (min(observations), PROBE):
            ram = observations[frame]
            roots[f"{label}@{frame}"] = (label, frame, x_ticks(ram), ram_state(ram))
    assert len(roots) <= 16
    return roots, checked


def screen(roots, checked):
    by_frame = {}
    for tag, (_, frame, x, move) in roots.items():
        by_frame.setdefault(frame, []).append((x, move, tag))
    active, leaders = {}, {}
    steps, peak = 0, 0
    for frame in range(min(by_frame), LAST):
        for x, move, tag in by_frame.get(frame, []):
            if move not in active or x < active[move][0]:
                active[move] = x, tag, b""
        if frame + 1 >= FIRST:
            ranked = sorted(
                (x + remaining_motion(move[0], frame), x, move, tag, path)
                for move, (x, tag, path) in active.items() if move[0] <= -19 and move[2] >= 19
            )
            profiles = {}
            for projected, x, move, tag, path in ranked:
                if move[3] in (1, 2):
                    profiles.setdefault((move[2] >= 25, move[3]), dict(
                        root=tag, position_ticks=x, movement=move, history=list(path),
                        relaxed_deadline_ticks=projected))
            leaders[frame + 1] = list(profiles.values())
        if frame + 1 == LAST:
            break

        following = {}
        relaxed = {v: remaining_motion(v, frame + 1) for v in range(-40, 41)}
        for move, (x, tag, path) in active.items():
            for raw, choice in GROUND:
                if steps >= MAX_STEPS:
                    return dict(status="incomplete", model_updates=steps, peak=peak, incomplete_at=frame + 1)
                after = advance(move, choice)
                pos = x + after[0]
                steps += 1
                if not WEST <= pos <= EAST or pos + relaxed[after[0]] > MOUTH + 8 * 16:
                    continue
                if after not in following or pos < following[after][0]:
                    following[after] = pos, tag, path + bytes((raw,))
                if len(following) > MAX_STATES:
                    return dict(status="incomplete", model_updates=steps, peak=len(following), incomplete_at=frame + 1)
        active = following
        peak = max(peak, len(active))
    return dict(status="complete", roots=roots, checked_movements=checked,
                model_updates=steps, peak=peak, leaders=leaders)


def playback_config(roots, report):
    scout = east_plans(west_leaders(), west_plans())
    plans, seen = {}, set()
    for raw_launch, entries in report["leaders"].items():
        launch = int(raw_launch)
        for index, entry in enumerate(entries, 1):
            label, beginning, _, _ = roots[entry["root"]]
            prefix = scout[label][:beginning - BRANCH] + tuple(map(mask, entry["history"]))
            assert len(prefix) == launch - BRANCH - 1
            for hold, coast, down in product(range(5, 11), (False, True), (DOWN, LEFT_DOWN)):
                suffix = (LEFT_A,) * hold + (COAST if coast else LEFT,) * (16548 - launch - hold)
                history = prefix + suffix + (down, DOWN, DOWN)
                assert len(history) == 16550 - BRANCH
                if history not in seen:
                    seen.add(history)
                    identifier = f"j{launch}-p{index}-a{hold}-c{int(coast)}-d{int(down == DOWN)}"
                    plans[identifier] = history
    assert len(plans) <= 960
    castle = {"0x075f": 7, "0x075c": 3, "0x0770": 1, "0x0772": 3}
    latch = {**castle, **WATER, "0x074e": 3, "0x000e": 3, "0x006d": 13,
             "0x0086": {"min": 68, "max": 76}, "0x00ce": 80, "0x00b5": 1}
    ready = {**castle, **WATER, "0x074e": 0, "0x000e": 8, "0x006d": 0}
    latch_event = event("water-pipe", 16548, 16556, latch)
    latch_event["previous"] = {"0x000e": 8}
    section = event("playable-water", 16705, END, ready)
    section["kind"] = "section"
    job = configuration(plans, END, [latch_event, section], ((16523, 16551),))
    assert job["limits"]["max_emulated_frames"] <= 347_307
    return job


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("check", "screen", "play"))
    action = parser.parse_args().action
    assert digest(PARENT) == PARENT_HASH and HARNESS.is_file()
    roots, checked = archived_roots()
    print(f"{len(roots)} observed roots, {checked} matching archived ground updates.")
    if action == "check":
        tag, (_, beginning, _, _) = next(iter(roots.items()))
        model_stub = {"leaders": {FIRST: [dict(root=tag, history=[2] * (FIRST - beginning - 1))]}}
        job = playback_config(roots, model_stub)
        validate_config(job, h.read_movie(PARENT)[3])
        return
    report = OUT / "return-screen.json"
    if action == "screen":
        result = screen(roots, checked)
        with report.open("x") as stream:
            json.dump(result, stream, indent=2)
            stream.write("\n")
        print(result["status"], "modeled updates", result["model_updates"])
        return
    result = json.loads(report.read_text())
    if result["status"] != "complete":
        print("The ground calculation reached its defined limit.")
        return
    job = playback_config(roots, result)
    if not job["trials"]:
        print("No pose qualified for the defined real jump inputs.")
        return
    validate_config(job, h.read_movie(PARENT)[3])
    play("return", job)


if __name__ == "__main__":
    main()
