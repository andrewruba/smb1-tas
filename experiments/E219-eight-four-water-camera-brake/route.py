#!/usr/bin/env python3
"""Compare grounded camera-step braking and the return to the 8-4 water pipe."""

import argparse
from collections import Counter, defaultdict
from itertools import product
import json
from pathlib import Path
import subprocess
import sys


ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "local/experiments/E219"
sys.path.insert(0, str(ROOT / "experiments/E213-eight-four-earlier-west-floor"))
from scout import (BRANCH, COAST, EAST_FLOOR, HARNESS, PARENT, PARENT_HASH, ROOM, WATER,
                   camera_x, configuration, digest, event, h, native_file, read_rows,
                   remaining_motion, validate_config, x_ticks)
from return_scout import DOWN, END, LEFT, LEFT_A, LEFT_DOWN, PROBE, on_loaded_floor, screen
from recover import advance, input_class, mask, ram_state, scroll


LANDING = 16501
CAP_DIRECTORY = "cap-002"
PATH = "r1-j16461-a15-f0-c0-b0"
EAST_RUN = "d4c825219164971f6a5b76d4fc999f211f17a4c418cb29ac5a51bbc5f28d0a37"
EAST_TRACE = "598f15506ca2b53a01c31fa53474720b0c2899c3f63515f4fa11560f92461411"
PATH_MOVIE = "aac0b5f2b2cc01b0d7d8469586d45cad674b91c41c3ca1f5541f73f8892e7c1c"
PULSES = {
    "run": (65, 65, 66),
    "run-both": (65, 3, 66),
    "run-both-b": (65, 67, 66),
    "neutral-right": (0, 1, 66),
    "neutral-both": (0, 3, 66),
    "walk-both": (1, 3, 66),
    "both-both": (3, 3, 66),
    "both-run": (3, 65, 66),
    "both-right": (3, 1, 66),
    "both-left": (3, 66, 66),
}


def grounded_step(x, c, movement, raw):
    moved = advance(movement, input_class(raw, True, True))
    after = x + moved[0]
    return after, scroll(c, x, after), moved


def archived():
    trace = native_file("east", "trace.csv")
    folder = trace.parent
    assert digest(trace) == EAST_TRACE and digest(folder / "run.json") == EAST_RUN
    run = json.loads((folder / "run.json").read_text())
    observed = {}
    old_loads = Counter()
    control = {}
    for row in read_rows(trace):
        frame, label = int(row["frame"]), row["episode_id"]
        if label == "baseline" or frame not in (LANDING, LANDING + 1, LANDING + 2):
            continue
        ram = bytes.fromhex(row["ram_hex"])
        if label == PATH:
            control[frame] = ram
        if frame == 16503 and on_loaded_floor(ram):
            old_loads[ram_state(ram)[0]] += 1
        if frame != LANDING or (ram[0x0e], ram[0x1d], ram[0xce], ram[0x57],
                                ram[0x783], camera_x(ram)) != (8, 0, 128, 40, 0, 3341):
            continue
        x, c, movement = x_ticks(ram), camera_x(ram), ram_state(ram)
        _, camera, moved = grounded_step(*grounded_step(x, c, movement, 0), 1)
        if camera == 3345 and moved[0] == 24:
            assert (ram[0x71f], ram[0x73d], ram[0x755], ram[0x490], ram[0x785],
                    ram[0x723], ram[0x750], ram[0x751]) == (2, 13, 112, 255, 0, 0, 101, 1)
            observed.setdefault((x, movement), (label, ram))
    assert len(observed) == 17 and sum(old_loads.values()) == 216 and min(old_loads) == 33
    assert len(control) == 3
    one, two, three = map(control.__getitem__, (16501, 16502, 16503))
    assert (x_ticks(one), ram_state(one)[:2], camera_x(one)) == (55252, (40, 180), 3341)
    assert (x_ticks(two), ram_state(two)[:2], camera_x(two)) == (55292, (40, 152), 3343)
    assert (x_ticks(three), ram_state(three)[:2], camera_x(three)) == (55332, (40, 124), 3346)
    assert (three[0x71f], three[0x73d], three[0x750], three[0x751]) == (0, 18, 2, 0)
    start = (x_ticks(two), camera_x(two), ram_state(two))
    x, c, movement = grounded_step(*start, 3)
    assert (x, c, movement[:5]) == (55316, 3345, (24, 104, 24, 3, 1))
    assert digest(folder / "candidates" / f"{PATH}.fm2") == PATH_MOVIE
    parent = h.read_movie(PARENT)[3]
    roots = {}
    for index, (label, ram) in enumerate(observed.values(), 1):
        name = f"{label}.fm2"
        movie = folder / "candidates" / name
        assert digest(movie) == run["candidate_sha256"][name]
        _, lines, movie_rows, inputs = h.read_movie(movie)
        assert inputs[:BRANCH] == parent[:BRANCH]
        assert all(command == parent[frame][0] and other == parent[frame][2]
                   for frame, (command, _, other) in enumerate(inputs[BRANCH:LANDING], BRANCH))
        prefix = tuple(lines[i].decode("ascii").split("|")[2].replace(" ", ".")
                       for i in movie_rows[BRANCH:LANDING])
        assert tuple(h.button_mask(buttons) for buttons in prefix) == tuple(
            raw for _, raw, _ in inputs[BRANCH:LANDING])
        roots[f"s{index:02}"] = (label, ram, prefix)
    return roots, parent


def initial_histories(roots):
    return {f"{root}-{pulse}": prefix + tuple(map(mask, pads)) + (LEFT,) * (PROBE - 16504)
            for root, (_, _, prefix) in roots.items() for pulse, pads in PULSES.items()}


def verify_original_prefixes(roots, job):
    _, parent_lines, parent_rows, _ = h.read_movie(PARENT)
    parent_rows = parent_rows[:LANDING]
    expected = {}
    folder = native_file("east", "trace.csv").parent / "candidates"
    for root, (label, _, _) in roots.items():
        _, lines, movie_rows, _ = h.read_movie(folder / f"{label}.fm2")
        expected[root] = tuple(lines[index] for index in movie_rows[:LANDING])
    for trial in job["trials"]:
        rendered = h.edited_movie(parent_lines, parent_rows, {
            "edits": [dict(edit, length=min(edit["length"], LANDING - edit["frame"] + 1))
                      for edit in trial["edits"] if edit["frame"] <= LANDING],
        }).splitlines(keepends=True)
        root = trial["id"].split("-", 1)[0]
        assert tuple(rendered[index] for index in parent_rows) == expected[root], trial["id"]


def initial_job(histories):
    signals = [event("water-selected", 16502, PROBE, {**ROOM, **WATER}),
               event("water-floor", 16502, PROBE, {**EAST_FLOOR, **WATER})]
    job = configuration(histories, PROBE, signals, ((LANDING, PROBE),))
    assert len(histories) == 170 and job["limits"]["max_emulated_frames"] == 40_287
    return job


def playback(name, job, parent):
    validate_config(job, parent)
    OUT.mkdir(parents=True, exist_ok=True)
    path = OUT / f"{name}.json"
    with path.open("x") as stream:
        json.dump(job, stream, indent=2)
        stream.write("\n")
    subprocess.run([sys.executable, str(HARNESS), "--movie", str(PARENT),
                    "--config", str(path), "--out", str(OUT / name),
                    "--timeout", "180"], cwd=ROOT, check=True)


def observed_floor(roots, histories):
    folder = OUT / CAP_DIRECTORY
    run = json.loads((folder / "run.json").read_text())
    path = folder / "trace.csv"
    assert run["status"] == "complete" and run["counters"]["control_replays"] == 1
    assert run["outputs_sha256"]["trace.csv"] == digest(path)
    by_history = defaultdict(dict)
    for row in read_rows(path):
        label = row["episode_id"]
        if label in histories:
            ram = bytes.fromhex(row["ram_hex"])
            by_history[label][int(row["frame"])] = ram
    assert len(by_history) == len(histories)
    candidates, checks = {}, 0
    for label, rows in sorted(by_history.items()):
        root, pulse = label.split("-", 1)
        assert rows[LANDING] == roots[root][1]
        for frame in range(16502, 16505):
            before, after = rows[frame - 1], rows[frame]
            x, c, moved = grounded_step(x_ticks(before), camera_x(before), ram_state(before),
                                        PULSES[pulse][frame - 16502])
            assert (x, c, moved) == (x_ticks(after), camera_x(after), ram_state(after)), (label, frame)
            checks += 1
        observed = {frame: ram for frame, ram in rows.items() if on_loaded_floor(ram)}
        if not observed:
            continue
        first = min(observed)
        if first > 16505 or not 0 <= ram_state(observed[first])[0] <= 24:
            continue
        for frame in (first, PROBE):
            if frame in observed:
                ram = observed[frame]
                candidates[f"{label}@{frame}"] = (label, frame, x_ticks(ram), ram_state(ram))
    return candidates, checks


def fallback(candidates):
    ranked = []
    for tag, (_, frame, x, moved) in candidates.items():
        if frame != PROBE:
            continue
        for _ in range(PROBE + 1, 16533):
            moved = advance(moved, input_class(66, True, True))
            x += moved[0]
        ranked.append((x + remaining_motion(moved[0], 16532), x, tag, moved))
    return {"16533": [dict(root=tag, position_ticks=x, movement=moved,
                           history=[66] * (16532 - PROBE), relaxed_deadline_ticks=projected)
                      for projected, x, tag, moved in sorted(ranked)[:4]]}


def return_job(histories, report):
    plans, seen = {}, set()
    for launch_string, choices in report["leaders"].items():
        launch = int(launch_string)
        for i, leader in enumerate(choices, 1):
            label, first, _, _ = report["roots"][leader["root"]]
            prefix = histories[label][:first - BRANCH] + tuple(map(mask, leader["history"]))
            assert len(prefix) == launch - BRANCH - 1
            for hold, coast, down in product(range(5, 11), (False, True), (DOWN, LEFT_DOWN)):
                pads = prefix + (LEFT_A,) * hold + (COAST if coast else LEFT,) * (16548 - launch - hold)
                pads += (down, DOWN, DOWN)
                if pads not in seen:
                    seen.add(pads)
                    plans[f"j{launch}-p{i}-a{hold}-c{int(coast)}-d{int(down == DOWN)}"] = pads
    castle = {"0x075f": 7, "0x075c": 3, "0x0770": 1, "0x0772": 3}
    latch = event("water-pipe", 16546, 16556,
                  {**castle, **WATER, "0x074e": 3, "0x000e": 3, "0x006d": 13,
                   "0x0086": {"min": 68, "max": 76}, "0x00ce": 80, "0x00b5": 1})
    latch["previous"] = {"0x000e": 8}
    ready = event("playable-water", 16705, END,
                  {**castle, **WATER, "0x074e": 0, "0x000e": 8, "0x006d": 0})
    ready["kind"] = "section"
    mouth = event("mouth-support", 16540, 16551,
                  {**ROOM, **WATER, "0x006d": 13, "0x0086": {"min": 68, "max": 76},
                   "0x001d": 0, "0x00ce": 80})
    job = configuration(plans, END, [mouth, latch, ready], ((16525, 16551),))
    assert len(plans) <= 960 and job["limits"]["max_emulated_frames"] <= 347_307
    return job


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("check", "cap", "screen", "return"))
    stage = parser.parse_args().stage
    assert digest(PARENT) == PARENT_HASH
    roots, parent = archived()
    histories = initial_histories(roots)
    if stage in ("check", "cap"):
        job = initial_job(histories)
        validate_config(job, parent)
        verify_original_prefixes(roots, job)
        print(f"{len(roots)} archived poses, {len(histories)} original prefixes checked.", flush=True)
        if stage == "cap":
            playback(CAP_DIRECTORY, job, parent)
        return
    path = OUT / "screen.json"
    if stage == "screen":
        candidates, checks = observed_floor(roots, histories)
        result = screen(candidates, checks) if candidates else dict(status="no-loaded-caps")
        if result["status"] == "complete" and not any(result["leaders"].values()):
            result["leaders"] = fallback(candidates)
            result["fallback"] = True
        with path.open("x") as stream:
            json.dump(result, stream, indent=2)
            stream.write("\n")
        print({key: value for key, value in result.items() if key not in ("roots", "leaders")})
        return
    result = json.loads(path.read_text())
    if result["status"] != "complete" or not any(result["leaders"].values()):
        print("No complete return preparation selected.")
        return
    playback("return-001", return_job(histories, result), parent)


if __name__ == "__main__":
    main()
