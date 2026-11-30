#!/usr/bin/env python3
"""Replay small changes to the first two running jumps after E441's lift."""

import argparse
import importlib.util
from itertools import product
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
OUT = ROOT / "local/experiments/E445"
MOVIE = HERE.parent / "E441-four-two-west-lift-contact/candidates/lift-fast-shore.fm2"
PIN = OUT.parent / "E441/fceux-earlier-thin-strip-a6-on-6970-left-prep"
VERIFY = HERE.parent / "E105-eight-four-nearer-fish/verify.py"
HELPER = HERE.parent / "E434-four-two-west-return-subpixels/trim.py"
spec = importlib.util.spec_from_file_location("shore_replays", HELPER)
replay = importlib.util.module_from_spec(spec)
spec.loader.exec_module(replay)
replay.OUT = replay.floor.OUT = OUT
replay.MOVIES["shore"] = MOVIE
stairs = replay.stairs
floor = replay.floor

FIRST, NEAR, END = 7044, 7090, 7163
CHECKPOINTS = (7044, 7071, 7090, 7145, 7152, 7159, 7160, 7163)
RB, LB, A = 65, 66, 128


def point(date, ram):
    row = floor.describe(date, ram)
    x16 = stairs.pose(ram).x
    camera = 256 * ram[0x71A] + ram[0x71C]
    flags = tuple(ram[0x0F:0x15])
    plants = tuple((slot, ram[0x6E + slot] * 256 + ram[0x87 + slot], ram[0xCF + slot])
                   for slot, flag in enumerate(flags) if flag and ram[0x16 + slot] == 0x0D)
    engine = ram[0x0E]
    live = (ram[0x75F], ram[0x75C], ram[0x770], ram[0x772], engine, ram[0xB5]) == (3, 1, 1, 3, 8, 1)
    return dict(row, x16=x16, camera=camera, gap=x16 // 16 - camera, engine=engine, live=live,
                destination=tuple(ram[0x750:0x752]), saved_scroll=ram[0x6FF], plants=plants,
                enemy_flags=flags, enemy_offset=ram[0x739], parser_task=ram[0x71F])


def schedules(original, first, last, launches, holds, preps):
    cases = {}
    seen = set()
    for launch, held, prep in product(launches, holds, preps):
        pads = dict.fromkeys(range(first, last + 1), RB)
        pads[launch - 1] = prep
        for date in range(launch, min(launch + held, last + 1)):
            pads[date] |= A
        edits = {date: pad for date, pad in pads.items() if original[date] != pad}
        key = tuple(edits.items())
        if key not in seen:
            cases[f"j{launch}-a{held}-p{prep}"] = edits
            seen.add(key)
    return cases


def batch(label, end, jobs, budget, pinned):
    replay.CHECK = replay.END = end
    return replay.replay(label, "shore", FIRST, jobs, budget, pinned)


def root_groups(first):
    states = {}
    for label, taped in first.items():
        pose = point(NEAR, taped[NEAR])
        if not pose["live"] or pose["raw"] != 40 or pose["destination"] != (47, 0):
            continue
        fields = ("x16", "y", "state", "vy", "y_force", "y_fraction", "fall", "camera", "force",
                  "enemy_flags", "plants", "parser_task", "side_timer")
        key = tuple(pose[field] for field in fields)
        states.setdefault(key, (label, pose))
    ranked = sorted(states.values(), key=lambda pair: (-pair[1]["x16"], -pair[1]["gap"], pair[1]["state"], pair[1]["y"]))
    picked, different = [], set()
    for row in ranked:
        pose = row[1]
        support = (pose["state"], pose["y"], pose["vy"], pose["y_fraction"], pose["gap"])
        if support not in different:
            picked.append(row)
            different.add(support)
    picked.extend(pair for pair in ranked if pair not in picked)
    return len(ranked), picked[:4]


def pin(leader, replay_rows):
    movie = floor.movie_for("far", leader["case"])
    assert replay.changed_rows(MOVIE, movie) == sorted(leader["edits"])
    folder = OUT / "fceux-source-lead"
    validation = folder / "validation.json"
    if validation.is_file() and floor.load(validation)["status"] == "failed":
        assert (folder / "trace.csv").stat().st_size == 0, "The first replay has a partial trace"
        folder = OUT / "fceux-source-lead-retry"
    if not folder.exists():
        subprocess.run([sys.executable, "-B", str(VERIFY), "--movie", str(movie), "--out", str(folder),
                        "--start", str(FIRST), "--end", str(END)], cwd=ROOT, check=True, stdout=sys.stderr,
                       env=dict(os.environ, QT_QPA_PLATFORM="minimal", SDL_VIDEODRIVER="dummy"))
    pinned, sha = stairs.pinned(folder, movie, FIRST, END)
    assert pinned == replay_rows[leader["case"]]
    selected = HERE / "candidates/fast-shore-source-approach.fm2"
    selected.parent.mkdir(exist_ok=True)
    shutil.copyfile(movie, selected)
    return dict(movie=selected.relative_to(HERE).as_posix(), movie_sha256=floor.digest(movie),
                trace_sha256=sha, matched_samples=len(pinned))


def compare(screen_only):
    pinned, sha = stairs.pinned(PIN, MOVIE, FIRST, END)
    start = point(FIRST, pinned[FIRST])
    assert (start["x16"], start["y"], start["raw"], start["camera"], start["destination"]) == (17164, 176, 40, 941, (47, 0))
    bitmap = stairs.movie_pads(MOVIE)
    original = {date: replay.decode(bitmap[date - 1]) for date in range(FIRST, END + 1)}
    near = schedules(original, FIRST + 1, NEAR, range(7057, 7065), (18, 21, 23, 25, 27, 29), (RB,))
    near_rows, first_receipt = batch("near", NEAR, near, 10_000, pinned)
    distinct, roots = root_groups(near_rows)
    report = dict(control_movie_sha256=floor.digest(MOVIE), control_trace_sha256=sha,
                  control={date: point(date, pinned[date]) for date in CHECKPOINTS},
                  first_batch=first_receipt, distinct_roots=distinct, chosen=roots)
    if not roots:
        return report

    far = schedules(original, NEAR + 1, END, range(7097, 7105), (16, 18, 20, 22), (RB, LB))
    jobs = {f"{i + 1}-{label}": near[root] | changes
            for i, (root, _) in enumerate(roots) for label, changes in far.items()}
    far_rows, second_receipt = batch("far", END, jobs, 38_000, pinned)
    outcomes = []
    for case, rows in far_rows.items():
        root = roots[int(case.split("-", 1)[0]) - 1][0]
        assert rows[NEAR] == near_rows[root][NEAR]
        samples = {date: point(date, rows[date]) for date in CHECKPOINTS}
        top = next((point(date, rows[date]) for date in range(7140, END + 1)
                    if rows[date][0x1D] == 0 and rows[date][0xCE] == 128 and stairs.pose(rows[date]).x >= 1332 * 16
                    and rows[date][0x0E] == 8), None)
        first_loss = next((point(date, rows[date]) for date in range(7145, END + 1) if rows[date][0x0E] != 8), None)
        outcomes.append(dict(case=case, edits=jobs[case], samples=samples, first_source_top=top, first_loss=first_loss))
    live_approach = [row for row in outcomes if row["samples"][7152]["live"] and row["samples"][7152]["destination"] == (47, 0)]
    eligible = [row for row in live_approach if row["samples"][7152]["gap"] >= 132 and row["samples"][7152]["x16"] >= 21386]
    leader = max(eligible or live_approach, key=lambda row: (row["samples"][7152]["x16"], row["samples"][7160]["live"],
                 row["samples"][7152]["gap"], row["samples"][7152]["raw"]), default=None)
    if leader:
        frames = far_rows[leader["case"]]
        leader["cap_steps_to_7152"] = sum(stairs.pose(frames[f]).x - stairs.pose(frames[f - 1]).x == 40
                                          and frames[f][0x57] == 40 for f in range(FIRST + 1, 7153))
    proof = pin(leader, far_rows) if leader and not screen_only else None
    floor.report(OUT / "all-results.json", outcomes)
    return dict(report, second_batch=second_receipt, live_approaches=len(live_approach), qualifying=len(eligible),
                leader=leader, pinned_leader=proof)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--screen-only", action="store_true", help="skip the independent FCEUX replay")
    print(json.dumps(compare(parser.parse_args().screen_only), indent=2))
