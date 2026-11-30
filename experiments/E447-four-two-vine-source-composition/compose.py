#!/usr/bin/env python3
"""Combine two measured Super Mario Bros. controller schedules at the 4-2 source."""

import argparse
import importlib.util
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
OUT = ROOT / "local/experiments/E447"
E445 = HERE.parent / "E445-four-two-fast-shore-carry"
MOVIE = E445 / "candidates/fast-shore-source-approach.fm2"
FIRST, GATE, END = 7004, 7160, 7163
MOUTH = range(1348, 1357)


def experiment_module(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    result = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(result)
    return result


shore = experiment_module("source_shore_observer", E445 / "shore.py")
brake = experiment_module("source_ground_inputs", HERE.parent / "E289-four-two-wide-source-brake/brake.py")
replay, floor, stairs = shore.replay, shore.floor, shore.stairs
replay.OUT = floor.OUT = OUT
replay.MOVIES["composition"] = MOVIE
replay.CHECK = replay.END = END


def controls():
    benchmark = floor.load(E445 / "evidence.json")["pinned_leader"]
    assert benchmark["movie_sha256"] == floor.digest(MOVIE)
    first, first_sha = stairs.pinned(shore.PIN, shore.MOVIE, FIRST, 7044)
    last, last_sha = stairs.pinned(shore.OUT / "fceux-source-lead-retry", MOVIE, 7044, END)
    assert benchmark["trace_sha256"] == last_sha
    changed = replay.changed_rows(shore.MOVIE, MOVIE)
    assert changed and min(changed) == 7045 and first[7044] == last[7044]
    return first | last, (first_sha, last_sha)


def search(start, ram):
    origin = shore.point(start, ram)
    gap = origin["gap"]
    frontier = {(brake.movement(ram), origin["x16"]): b""}
    checks, layers, hits = 0, {}, {}
    for date in range(start + 1, GATE + 1):
        following = {}
        before = len(hits)
        for (motion, x), path in frontier.items():
            attempts = brake.choices(motion, latch=True)
            checks += len(attempts)
            for after, pad in attempts:
                arrived = x + after[0]
                column = arrived // 16
                camera = column - gap
                if column == x // 16 and column in MOUTH and camera <= 1224:
                    hits.setdefault((date, camera, arrived, after[1]), path + bytes((pad,)))
            if date < GATE:
                moves = brake.choices(motion)
                checks += len(moves)
                for after, pad in moves:
                    arrived = x + after[0]
                    if arrived // 16 <= min(1356, 1224 + gap) and brake.pace_possible(after[0], arrived, GATE - date):
                        following.setdefault((after, arrived), path + bytes((pad,)))
        assert checks <= 1_500_000 and len(following) <= 160_000, (date, checks, len(following))
        layers[date] = dict(frontier=len(frontier), distinct_hits=len(hits) - before)
        frontier = following
    dates, selected = set(), []
    ranked = sorted(hits)
    for key in ranked:
        if key[0] not in dates:
            selected.append(key)
            dates.add(key[0])
    selected.extend(key for key in ranked if key not in selected)
    leaders = [dict(frame=f, camera=cam, x16=x, force=force, pads=list(hits[(f, cam, x, force)]))
               for f, cam, x, force in selected[:16]]
    return leaders, dict(root=origin, checks=checks, layers=layers, distinct_hits=len(hits))


def observed(rows):
    points = {date: shore.point(date, ram) for date, ram in rows.items()}
    vine = next((date for date, ram in rows.items() if ram[0x398] and ram[0x14] and ram[0x1B] == 47), None)
    plant = next((date for date, pose in points.items() if any(x == 1352 for _, x, _ in pose["plants"])), None)
    latched = next((date for date, ram in rows.items() if date >= 7145 and ram[0x0E] == 3), None)
    reroute = next((date for date, pose in points.items() if date >= 7145 and pose["destination"] != (47, 0)), None)
    dates = {7027, 7055, 7085, 7148, 7152, 7159, 7160, END} | {f for f in (latched, reroute) if f is not None}
    return dict(vine_frame=vine, first_source_plant=plant, latch=latched, first_new_destination=reroute,
                samples={date: points[date] for date in sorted(dates)})


def pin(batch, label, rows):
    movie = floor.movie_for(batch, label)
    path = OUT / "fceux-combination"
    receipt = path / "validation.json"
    if receipt.is_file() and floor.load(receipt)["status"] == "failed":
        assert (path / "trace.csv").stat().st_size == 0
        path = OUT / "fceux-combination-retry"
    if not path.exists():
        subprocess.run([sys.executable, "-B", str(shore.VERIFY), "--movie", str(movie), "--out", str(path),
                        "--start", str(FIRST), "--end", str(END)], cwd=ROOT, check=True, stdout=sys.stderr,
                       env=dict(os.environ, QT_QPA_PLATFORM="minimal", SDL_VIDEODRIVER="dummy"))
    anchored, sha = stairs.pinned(path, movie, FIRST, END)
    assert anchored == rows
    selected = HERE / "candidates/vine-source-approach.fm2"
    selected.parent.mkdir(exist_ok=True)
    shutil.copyfile(movie, selected)
    return dict(batch=batch, label=label, movie=selected.relative_to(HERE).as_posix(), movie_sha256=floor.digest(movie),
                trace_sha256=sha, matched_samples=len(anchored))


def room_verification(pinned, previous):
    folder = OUT / "fceux-room"
    if not (folder / "validation.json").is_file():
        return None
    rows, sha = stairs.pinned(folder, HERE / pinned["movie"], 7148, 7240)
    overlap = set(rows) & set(previous)
    assert all(rows[date] == previous[date] for date in overlap)
    appearance = next(date for date, ram in rows.items() if date > GATE and ram[0x0E] == 7)
    ready = next((date for date, ram in rows.items() if date > appearance and ram[0x0E] == 8), None)
    return dict(trace_sha256=sha, matching_samples=len(overlap), first_room=shore.point(appearance, rows[appearance]),
                playable=shore.point(ready, rows[ready]) if ready else None)


def run(screen_only):
    parent, trace_shas = controls()
    original = stairs.movie_pads(MOVIE)
    assert all(replay.decode(original[date - 1]) == 65 for date in range(7005, 7029))
    vine_edits = {date: 193 for date in range(7005, 7029)}
    trial = "vine-and-source-jumps"
    first_rows, first = replay.replay("composition", "composition", FIRST, {trial: vine_edits}, 8_000, parent)
    combined = first_rows[trial]
    early = observed(combined)
    ready = next((date for date in range(7145, 7153) if combined[date][0x0E] == 8 and combined[date][0xCE] == 128
                  and combined[date][0x1D] == 0 and combined[date][0x57] == 40
                  and 1332 * 16 <= brake.position(combined[date]) < 1348 * 16), None)
    leaders, maths = search(ready, combined[ready]) if ready is not None else ([], None)
    outcomes, second = [], None
    if leaders:
        cases = {f"down-{index:02}": vine_edits | {date: pad for date, pad in enumerate(item["pads"], ready + 1)}
                 for index, item in enumerate(leaders, 1)}
        trials, second = replay.replay("mouth", "composition", FIRST, cases, 11_000, parent)
        outcomes = [dict(observed(rows), case=label, projection=item)
                    for (label, rows), item in zip(trials.items(), leaders, strict=True)]
        assert all(trials[item["case"]][ready] == combined[ready] for item in outcomes)
    retained = [row for row in outcomes if row["latch"] is not None and row["first_new_destination"] is None
                and row["samples"][END]["destination"] == (47, 0)]
    actual = [row for row in outcomes if row["latch"] is not None]
    matching = 0
    for row in actual:
        attempt = row["samples"][row["latch"]]
        predicted = row["projection"]
        matching += (attempt["frame"], attempt["camera"], attempt["x16"], attempt["saved_scroll"]) == (
            predicted["frame"], predicted["camera"], predicted["x16"], 0,
        )
    winner = min(retained or actual, key=lambda row: (row["latch"], row["projection"]["camera"], row["projection"]["x16"]), default=None)
    proof, room = None, None
    if not screen_only and early["vine_frame"] is not None and early["first_source_plant"] is None:
        proof = pin("mouth", winner["case"], trials[winner["case"]]) if winner else pin("composition", trial, combined)
        if winner:
            room = room_verification(proof, trials[winner["case"]])
    assert first["counters"]["emulated_frames"] + (second["counters"]["emulated_frames"] if second else 0) <= 19_000
    OUT.mkdir(parents=True, exist_ok=True)
    floor.report(OUT / "all-outcomes.json", outcomes)
    return dict(parent_movie_sha256=floor.digest(MOVIE), parent_trace_shas=trace_shas, first_batch=first, composition=early,
                brake_search=maths, second_batch=second, actual_latches=len(actual), matching_model_latches=matching,
                retained_at_7163=len(retained), earliest_selected_latch=winner, pinned=proof, room=room)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--screen-only", action="store_true", help="skip the independent FCEUX replay")
    print(json.dumps(run(parser.parse_args().screen_only), indent=2))
