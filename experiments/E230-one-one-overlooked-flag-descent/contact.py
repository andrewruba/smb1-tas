#!/usr/bin/env python3
"""Compare flag-base inputs after the archived left-facing 1-1 descent."""

import argparse
import json
from pathlib import Path
import subprocess
import sys


ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "local/experiments/E230"
sys.path[:0] = [str(ROOT / "experiments/E167-one-one-early-stair-input-screen"),
                str(ROOT / "scripts")]
import screen_contact as earlier
from try_inputs_v2 import h, validate_config


scout, physics = earlier.scout, earlier.physics
PARENT, EPISODE = "lead", "j1202h14-j1230h3"
MOVIE_SHA = "211b8c0201fda0ca95c41653169565d0e3e06e1d3548b3a8361e27701cf91c5c"
BREAK, END = 1281, earlier.END
PREFIX = bytes((2, 2, 2))
MAX_ADVANCES, MAX_STATES = 2_000_000, 250_000


def archive():
    folder = earlier.ARCHIVE / "scout-lead-001"
    trace = folder / "milestones.csv"
    run = json.loads((folder / "run.json").read_text())
    assert run["status"] == "complete" and run["counters"]["control_replays"] == 1
    assert earlier.PINS[PARENT] == run["outputs_sha256"][trace.name] == scout.digest(trace)
    rows = [row for row in physics.rows(trace) if row["episode_id"] == EPISODE]
    assert any(row["milestone_id"] == "early-top" for row in rows)
    observation = next(row for row in rows if row["milestone_id"] == "approach")
    ram = bytes.fromhex(observation["ram_hex"])
    assert int(observation["frame"]) == earlier.BRANCH
    assert (ram[0x0e], ram[0x787], tuple(ram[0x7f8:0x7fb])) == (8, 10, (3, 7, 0))
    original = physics.pose(ram)
    assert original not in earlier.roots(PARENT)
    motion = original.movement
    assert (motion.x16, motion.speed, motion.cache, motion.force, motion.moving, motion.facing) == (
        50_385, 40, 40, 144, 1, 2)
    assert (original.y, original.y_speed, original.y_fraction) == (149, 4, 248)
    movie = earlier.route_path(PARENT, EPISODE)
    assert MOVIE_SHA == run["candidate_sha256"][movie.name] == scout.digest(movie)
    return dict(parent=PARENT, episode=EPISODE, sha256=MOVIE_SHA), original


def fixed_descent(original):
    expected = ((50_423, 153, 38, 200), (50_460, 157, 37, 0), (50_495, 161, 35, 56))
    current = original
    for raw, outcome in zip(PREFIX, expected):
        current, engine = physics.step(current, raw)
        motion = current.movement
        assert (motion.x16, current.y, motion.speed, motion.force) == outcome and engine == 8
        assert motion.state == 1 and motion.collision == 255
    return current


def screen(root, start):
    frontier, contacts, counts = {start: PREFIX}, {}, []
    advances, complete = 0, True
    for frame in range(BREAK + 1, END + 1):
        following, direct = {}, 0
        for pose, pads in frontier.items():
            for raw in physics.choices(pose.movement.state == 0):
                if advances == MAX_ADVANCES or len(following) == MAX_STATES:
                    complete = False
                    break
                after, engine = physics.step(pose, raw)
                advances += 1
                new_pads = pads + bytes((raw,))
                if engine == 5:
                    direct += 1
                    m = after.movement
                    key = (frame, after.y, m.moving, m.running, m.cache)
                    old = contacts.get(key)
                    if old is None or m.x16 > round(old["x"] * 16):
                        lead = physics.summarize(frame, after, root, new_pads)
                        lead["projected_timer_start"] = earlier.projected_timer(frame, after)
                        contacts[key] = lead
                elif engine == 8 and frame < END and earlier.viable(after, END - frame):
                    following.setdefault(after, new_pads)
            if not complete:
                break
        counts.append(dict(frame=frame, states=len(following), contacts=direct, advances=advances))
        if not complete:
            break
        frontier = following
    return dict(complete=complete, results=list(contacts.values()), layers=counts)


def replay_job(stock, root, picks):
    rows = scout.movie_rows(stock)
    diagnostic = dict(root=root, pads=list(PREFIX))
    job = earlier.replay_config(rows, [diagnostic, *picks])
    if len(job["trials"]) >= 2:
        job["trials"][1]["id"] = "near-edge"
    job["trace_windows"] = [dict(start_frame=first, end_frame=last)
                            for first, last in ((1278, 1290), (1412, 1415), (1816, 1818), (2465, 2487))]
    job["milestones"].append(scout.event("near-edge-pose", BREAK, BREAK,
        {**scout.SURFACE, "0x000e": 8, "0x001d": 1, "0x006d": 12, "0x0086": 83, "0x00ce": 161,
         "0x0057": 35, "0x0705": 56, "0x0400": 240}))
    assert len(job["trials"]) <= 8 and job["limits"]["max_emulated_frames"] <= 15_768
    inputs = h.read_movie(stock)[3]
    validate_config(job, inputs)

    _, original_lines, original_rows, _ = h.read_movie(earlier.route_path(PARENT, EPISODE))
    _, own_lines, own_rows, _ = h.read_movie(stock)
    expected = tuple(original_lines[i] for i in original_rows[:earlier.BRANCH])
    for trial in job["trials"][1:]:
        prefix_edits = [dict(edit, length=min(edit["length"], earlier.BRANCH - edit["frame"] + 1))
                        for edit in trial["edits"] if edit["frame"] <= earlier.BRANCH]
        built = h.edited_movie(own_lines, own_rows, dict(edits=prefix_edits)).splitlines(keepends=True)
        assert tuple(built[i] for i in own_rows[:earlier.BRANCH]) == expected, trial["id"]
    return job


def write_json(path, report):
    with path.open("x") as stream:
        json.dump(report, stream, indent=2)
        stream.write("\n")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("check", "model", "play"))
    mode = parser.parse_args().stage
    physics.motion = earlier.motion
    stock, stock_sha = scout.PARENTS["stock"]
    assert scout.digest(stock) == stock_sha
    root, original = archive()
    start = fixed_descent(original)
    if mode == "check":
        prior = earlier.validate_model()
        earlier.check_cut()
        replay_job(stock, root, [])
        print(dict(archived_movie=root, prior_updates=prior, projected_x1281=start.movement.x16 / 16))
        return
    OUT.mkdir(parents=True, exist_ok=True)
    report_path = OUT / "model.json"
    if mode == "model":
        result = screen(root, start)
        write_json(report_path, result)
        print(dict(complete=result["complete"], contacts=len(result["results"]), layers=result["layers"]))
        return
    report = json.loads(report_path.read_text())
    picks = earlier.selected(dict(arms={PARENT: report})) if report["complete"] else []
    job = replay_job(stock, root, picks)
    config = OUT / "replay.json"
    write_json(config, job)
    write_json(OUT / "selected.json", picks)
    subprocess.run([sys.executable, str(ROOT / "scripts/try_inputs_v2.py"), "--movie", str(stock),
                    "--config", str(config), "--out", str(OUT / "replay-001"),
                    "--timeout", "180"], cwd=ROOT, check=True)


if __name__ == "__main__":
    main()
