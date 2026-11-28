#!/usr/bin/env python3
"""Try an earlier grounded return approach in stock NES Super Mario Bros."""

import argparse
import csv
from itertools import groupby, product
import json
from pathlib import Path
import subprocess
import sys


ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "experiments/E134-eight-four-shorter-turn-recovery"), str(ROOT / "scripts")]
from recover import camera_x, digest, mask, ram_state, remaining_motion, x_ticks
from try_inputs_v2 import h, validate_config


OUT = ROOT / "local/experiments/E245"
MOVIE = ROOT / "experiments/E241-eight-four-published-turn-transfer/candidates/published-turn.fm2"
PIN = ROOT / "local/experiments/E241/fceux-published-turn-001"
MOVIE_SHA = "2b4c25d9398a9dc8bf5e302458d7bbb5c5eab52b293b75053c1595f55a27e66c"
TRACE_SHA = "3005aa7e0c3f571245f291f85d30825177ace58d0340c7478279e05ef3e72851"
BRANCH, SCOUT_END, DOWN_AT, END = 16501, 16534, 16548, 16725
IDLE, RIGHT, LEFT, BOTH, A, DOWN = 64, 65, 66, 67, 128, 4
FACES = (IDLE, RIGHT, LEFT, BOTH)
ACTIVE = {"0x075f": 7, "0x075c": 3, "0x0770": 1, "0x0772": 3}
DEST = {"0x0750": 2, "0x0751": 0}
CASTLE = {**ACTIVE, **DEST, "0x074e": 3}


def read_rows(path):
    with path.open(newline="") as source:
        yield from csv.DictReader(source)


def control():
    report = json.loads((PIN / "validation.json").read_text())
    trace = PIN / "trace.csv"
    runtime = json.loads((ROOT / "toolchain.json").read_text())
    assert report["status"] == "complete"
    assert report["hashes"]["movie"] == digest(MOVIE) == MOVIE_SHA
    assert report["hashes"]["rom"] == runtime["baseline"]["rom_file_sha256"]
    assert report["hashes"]["emulator"] == runtime["fceux"]["binary_sha256"]
    assert report["trace_sha256"] == digest(trace) == TRACE_SHA
    observed = {int(row["frame"]): bytes.fromhex(row["ram_hex"]) for row in read_rows(trace)}
    assert (x_ticks(observed[BRANCH]), ram_state(observed[BRANCH])[:4],
            observed[BRANCH][0xCE], camera_x(observed[BRANCH])) == (55167, (23, 252, 23, 2), 128, 3335)
    return observed


def scout_inputs(arm):
    if arm == "ground":
        for turn, prep, recross in product(range(16508, 16512), (IDLE, RIGHT, BOTH), (0, 1)):
            path = {frame: LEFT for frame in range(turn, SCOUT_END + 1)}
            path[turn] = prep
            if recross:
                path.update(dict.fromkeys(range(turn + 2, turn + 4), RIGHT))
            yield f"t{turn}-p{prep}-r{recross}", path
        return
    hold = int(arm)
    for launch, prep, initial, pulse in product(range(16507, 16512), FACES, (IDLE, LEFT, BOTH), (0, 2, 3, 4)):
        path = {frame: LEFT for frame in range(launch, SCOUT_END + 1)}
        path[launch - 1] = prep
        path[launch] = initial
        if pulse:
            path.update(dict.fromkeys(range(launch + pulse, launch + pulse + 2), RIGHT))
        for frame in range(launch, launch + hold):
            path[frame] |= A
        yield f"a{launch}-h{hold}-p{prep}-i{initial}-r{pulse}", path


def edits(pads):
    groups = groupby(sorted(pads), key=pads.__getitem__)
    for raw, group in groups:
        frames = list(group)
        assert frames[-1] - frames[0] + 1 == len(frames)
        yield dict(frame=frames[0], length=len(frames), buttons=mask(raw))


def marker(label, first, last, state, kind="diagnostic"):
    return dict(id=label, kind=kind, start_frame=first, end_frame=last, when=state)


def config(paths, scout):
    end = SCOUT_END if scout else END
    milestones = [marker("selected-water", BRANCH + 1, SCOUT_END, {**CASTLE, "0x000e": 8})] if scout else [
        marker("entry", 16536, 16561, {**CASTLE, "0x000e": 3}),
        marker("water", 16705, END, {**ACTIVE, **DEST, "0x074e": 0, "0x000e": 8,
                                      "0x006d": 0, "0x0086": 56}, "section"),
    ]
    first_trace, last_trace = (16524, SCOUT_END) if scout else (16547, 16550)
    trials = [dict(id=name, edits=list(edits(path))) for name, path in paths]
    return dict(schema_version=2, branch_frame=BRANCH, end_frame=end, trials=trials, milestones=milestones,
                references={}, continuations=[], trace_windows=[dict(start_frame=first_trace, end_frame=last_trace)],
                limits=dict(max_episodes=len(trials) + 1,
                            max_emulated_frames=BRANCH + (len(trials) + 2) * (end - BRANCH)))


def run(label, job):
    bounds = validate_config(job, h.read_movie(MOVIE)[3])["bounds"]
    OUT.mkdir(parents=True, exist_ok=True)
    path = OUT / f"{label}.json"
    with path.open("x") as source:
        json.dump(job, source, indent=2)
        source.write("\n")
    print(label, bounds, flush=True)
    subprocess.run([sys.executable, "scripts/try_inputs_v2.py", "--movie", str(MOVIE),
                    "--config", str(path), "--out", str(OUT / f"{label}-001"), "--timeout", "180"],
                   cwd=ROOT, check=True)


def records(label, filename):
    folder = OUT / f"{label}-001"
    run = json.loads((folder / "run.json").read_text())
    path = folder / filename
    assert run["status"] == "complete" and run["counters"]["control_replays"] == 1
    assert run["outputs_sha256"][filename] == digest(path)
    return read_rows(path)


def point(row):
    frame, ram = int(row["frame"]), bytes.fromhex(row["ram_hex"])
    x, speed = x_ticks(ram), ram_state(ram)[0]
    return dict(id=row["episode_id"], frame=frame, x=x / 16, y=ram[0xCE], state=ram[0x1D],
                speed=speed, cache=ram[0x700], force=ram[0x705], camera=camera_x(ram),
                facing=ram[0x33], engine=ram[0x0E], effective_down=bool(ram[0x0B] & 4),
                destination=[ram[0x750], ram[0x751]],
                relaxed_x=(x + remaining_motion(speed, frame)) / 16)


def roots(archived):
    pools, selections, stock = {}, [], None
    for arm in ("1", "2", "ground"):
        label = f"scout-{arm}"
        selections.extend((arm, row["episode_id"], int(row["frame"]))
                          for row in records(label, "milestones.csv") if row["episode_id"] != "baseline")
        samples = records(label, "trace.csv")
        for row in samples:
            ram, frame = bytes.fromhex(row["ram_hex"]), int(row["frame"])
            if row["episode_id"] == "baseline":
                assert ram == archived[frame]
                if frame == 16531:
                    stock = dict(arm=arm, **point(row))
                continue
            if (ram[0x0E], ram[0x1D], ram[0xCE], ram[0x750], ram[0x751]) != (8, 0, 128, 2, 0):
                continue
            if frame > 16532 or not 3426 * 16 <= x_ticks(ram) < 3469 * 16:
                continue
            key = frame, x_ticks(ram), ram_state(ram), camera_x(ram), ram[0x490], ram[0x0D]
            pools.setdefault(key, dict(arm=arm, **point(row)))
    assert stock and stock["speed"] == -24
    ranked = sorted(pools.values(), key=lambda row: (row["relaxed_x"], row["frame"], row["speed"]))
    earlier = sorted((row for row in ranked if row["frame"] < 16531),
                     key=lambda row: (row["frame"], row["relaxed_x"]))
    chosen, names = [], set()
    for candidate in earlier[:1] + ranked:
        if candidate["id"] not in names:
            chosen.append(candidate)
            names.add(candidate["id"])
        if len(chosen) == 8:
            break
    best_left = {}
    for frame in (16529, 16530, 16531, 16532):
        best_left[frame] = min((row for row in ranked if row["frame"] == frame),
                               key=lambda row: (row["speed"], row["x"]), default=None)
    return chosen + [stock], dict(selected=len(selections), earliest=min((item[2] for item in selections), default=None),
                                  distinct_floor=len(ranked), early_floor=len(earlier),
                                  best_floor=ranked[:4], best_left_by_frame=best_left)


def return_inputs(chosen):
    prefix = dict(path for arm in ("1", "2", "ground") for path in scout_inputs(arm))
    for index, root in enumerate(chosen, 1):
        before = {frame: raw for frame, raw in prefix.get(root["id"], {}).items() if frame <= root["frame"]}
        waits = [(0, IDLE)] + list(product((1, 2), FACES))
        for (delay, steer), hold, pulse, down in product(waits, (3, 6, 10), (0, IDLE, RIGHT), (DOWN, DOWN | LEFT)):
            launch = root["frame"] + delay + 1
            path = {**before, **dict.fromkeys(range(root["frame"] + 1, launch), steer)}
            path.update(dict.fromkeys(range(launch, DOWN_AT), LEFT))
            if pulse:
                path[launch + 6] = pulse
            for frame in range(launch, launch + hold):
                path[frame] |= A
            path.update({DOWN_AT: down, DOWN_AT + 1: DOWN, DOWN_AT + 2: DOWN})
            yield f"r{index}-d{delay}-p{steer}-a{hold}-s{pulse}-e{down}", path


def summary(archived, chosen, scout):
    entries, waters, positions = [], [], []
    for part in range((len(chosen) + 2) // 3):
        label = f"return-{part}"
        for row in records(label, "milestones.csv"):
            if row["episode_id"] != "baseline":
                target = entries if row["milestone_id"] == "entry" else waters
                target.append((int(row["frame"]), label, row["episode_id"]))
        for row in records(label, "trace.csv"):
            frame = int(row["frame"])
            if row["episode_id"] == "baseline" and frame in archived:
                assert bytes.fromhex(row["ram_hex"]) == archived[frame]
            if row["episode_id"] != "baseline" and frame == DOWN_AT:
                positions.append(dict(batch=label, **point(row)))
    deadline = sorted((row for row in positions if row["y"] == 80 and row["effective_down"]),
                      key=lambda row: row["x"])
    return dict(parent_sha256=MOVIE_SHA, parent_trace_sha256=TRACE_SHA, scout=scout, roots=chosen,
                returned=len(positions), actual_entry_count=len(entries), actual_water_count=len(waters),
                earliest_entries=sorted(entries)[:4], earliest_water=sorted(waters)[:4],
                best_deadline=deadline[:4])


def verify_movie(label, native, trial, replay):
    movie = Path(__file__).with_name("candidates") / f"{label}.fm2"
    process = OUT / f"{native}-001" / "run.json"
    manifest = json.loads(process.read_text())
    movie_hash = digest(movie)
    assert manifest["candidate_sha256"][f"{trial}.fm2"] == movie_hash
    directory = OUT / replay
    result = json.loads((directory / "validation.json").read_text())
    trace = directory / "trace.csv"
    runtime = json.loads((ROOT / "toolchain.json").read_text())
    assert result["status"] == "complete" and result["trace_sha256"] == digest(trace)
    assert result["hashes"]["movie"] == movie_hash
    assert result["hashes"]["rom"] == runtime["baseline"]["rom_file_sha256"]
    assert result["hashes"]["emulator"] == runtime["fceux"]["binary_sha256"]
    observations = {int(row["frame"]): row["ram_hex"] for row in read_rows(trace)}
    matches = {}
    for file in ("trace.csv", "milestones.csv"):
        expected = [row for row in records(native, file) if row["episode_id"] == trial]
        assert all(observations[int(row["frame"])] == row["ram_hex"] for row in expected)
        matches[file] = [int(row["frame"]) for row in expected]
    assert matches["trace.csv"] and matches["milestones.csv"]
    return dict(movie_sha256=movie_hash, trace_sha256=digest(trace), matched=matches)


def finish(movie_hash):
    out = OUT / "finish-001"
    report = json.loads((out / "measurement.json").read_text())
    runtime = json.loads((ROOT / "toolchain.json").read_text())
    trace = out / "trace.csv"
    assert report["status"] == "complete" and report["trace_sha256"] == digest(trace)
    assert report["hashes"]["movie"] == movie_hash
    assert report["hashes"]["rom"] == runtime["baseline"]["rom_file_sha256"]
    assert report["hashes"]["emulator"] == runtime["fceux"]["binary_sha256"]
    calibration = ROOT / "local/experiments/E001/calibration-001/baseline-a"
    displayed = report["published_convention_frame"]
    images_match = []
    for frame in (17867, 17868, 17869):
        name = f"frame-{frame}.png"
        got = out / name
        images_match.append(got.exists() and digest(got) == digest(calibration / name))
    return dict(events=report["events"], displayed_axe=displayed, full_completion=report["full_completion"],
                playable_water=report["underwater_ready_frame"], baseline_png_matches=images_match,
                trace_sha256=digest(trace))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("check", "scout", "return", "report"))
    action = parser.parse_args().action
    archived = control()
    if action in ("check", "scout"):
        for arm in ("1", "2", "ground"):
            job = config(list(scout_inputs(arm)), True)
            if action == "check":
                print(arm, validate_config(job, h.read_movie(MOVIE)[3])["bounds"])
            else:
                run(f"scout-{arm}", job)
        return
    chosen, scout = roots(archived)
    if action == "return":
        paths = list(return_inputs(chosen))
        for part in range((len(chosen) + 2) // 3):
            # 162 distinct input schedules per root, at most three roots per batch.
            run(f"return-{part}", config(paths[486 * part:486 * (part + 1)], False))
    else:
        data = summary(archived, chosen, scout)
        selector = verify_movie("early-selector", "scout-1", "a16507-h1-p65-i64-r0", "fceux-selector-001")
        water = verify_movie("water-tie", "return-0", "r3-d1-p66-a6-s0-e4", "fceux-return-001")
        data["verified"] = dict(early_selector=selector, return_movie=water,
                                finish=finish(water["movie_sha256"]))
        print(json.dumps(data, indent=2))


if __name__ == "__main__":
    main()
