#!/usr/bin/env python3
"""Try small NES controller changes on E317's late first-corner release."""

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
OUT = ROOT / "local/experiments/E443"
E317 = HERE.parent / "E317-four-two-variable-corner-jump"
MOVIE = E317 / "candidates/corner-3-relative.fm2"
PIN = OUT.parent / "E317/fceux-corner-3-relative-001"
VERIFY = HERE.parent / "E105-eight-four-nearer-fish/verify.py"
HELPER = HERE.parent / "E434-four-two-west-return-subpixels/trim.py"
spec = importlib.util.spec_from_file_location("late_corner_replays", HELPER)
replay = importlib.util.module_from_spec(spec)
spec.loader.exec_module(replay)
replay.OUT = replay.floor.OUT = OUT
replay.MOVIES["late"] = MOVIE
stairs = replay.stairs
floor = replay.floor

FIRST, SEARCH_END, END = 6795, 6816, 6843
GAP, CAP, REFERENCE = 132, 40, 9016
R, L, B, A = 1, 2, 64, 128
RB, LB = R | B, L | B
HORIZONTAL_B = R | L | B
MASKS = (0, R, L, R | L, B, RB, LB, R | L | B)


def controls():
    data, trace_hash = stairs.pinned(PIN, MOVIE, FIRST, END)
    proof = next(row for row in floor.load(E317 / "evidence.json")["pinned"] if row["name"] == MOVIE.stem)
    assert proof["sha256"] == floor.digest(MOVIE) and proof["trace_sha256"] == trace_hash
    first, last = sample(FIRST, data[FIRST]), sample(END, data[END])
    assert (first["x16"], first["y"], first["raw"], first["force"], first["facing"], first["moving"],
            first["camera"], first["side_timer"]) == (7644, 124, 0, 172, 2, 2, 361, 16)
    assert (last["x16"], last["raw"], last["separation"]) == (8979, CAP, GAP)
    return data, trace_hash


def sample(date, ram):
    row = floor.describe(date, ram)
    x16 = stairs.pose(ram).x
    camera = 256 * ram[0x71A] + ram[0x71C]
    live = (ram[0x75F], ram[0x75C], ram[0x770], ram[0x772], ram[0x0E], ram[0xB5]) == (3, 1, 1, 3, 8, 1)
    return dict(row, x16=x16, camera=camera, separation=x16 // 16 - camera, live=live)


def edits_only(new, original):
    return {date: pad for date, pad in sorted(new.items()) if original[date] != pad}


def wall_jumps(original):
    choices = {}
    for launch, follow, held in product(MASKS, MASKS, (False, True)):
        choices[f"jump-{launch}-{follow}-{int(held) + 1}"] = {6798: launch | A, 6799: follow | (A if held else 0)}
    for date, bits in product((6796, 6797), MASKS):
        choices[f"wall-{date}-{bits}"] = {date: (original[date] & ~HORIZONTAL_B) | bits}
    for prep, launch in product(MASKS, (B, RB)):
        choices[f"delay-{prep}-{launch}"] = {6798: prep, 6799: launch | A}
    unique = {(): None}
    result = {}
    for label, chosen in choices.items():
        pads = edits_only(chosen, original)
        key = tuple(pads.items())
        if key not in unique:
            result[label] = pads
            unique[key] = label
    assert len(result) <= 159
    return result


def support(rows):
    for date, ram in rows.items():
        row = sample(date, ram)
        if row["live"] and row["state"] == 0 and row["y"] == 112 and row["sides"] == 255:
            return row
    return None


def optimistic(speed, count):
    return sum(min(CAP, max(0, speed) + 2 * elapsed) for elapsed in range(1, count + 1))


def shelf_states(grouped):
    unique = {}
    for name, frames in grouped.items():
        row = support(frames)
        if row is None:
            continue
        fields = ("frame", "x16", "camera", "raw", "force", "cache", "facing", "moving", "running", "timer",
                  "side_timer", "y_fraction", "fall")
        key = tuple(row[field] for field in fields)
        top = row["x16"] + optimistic(row["raw"], END - row["frame"])
        held = row["x16"] + optimistic(row["raw"], max(0, row["side_timer"] - 1))
        unique.setdefault(key, dict(case=name, shelf=row, x16_bound=top, held_gap=held // 16 - row["camera"]))
    return sorted(unique.values(), key=lambda row: (-row["x16_bound"], row["shelf"]["frame"], -row["held_gap"]))


def shelf_carries(ranked, starts, original):
    held = [row for row in ranked if row["held_gap"] >= GAP]
    open_camera = [row for row in ranked if row["held_gap"] < GAP]
    chosen = held[:5] + open_camera[:1] if held else open_camera[:6]
    jobs, parents = {}, {}
    seen = {()}
    for row in chosen:
        label, at = row["case"], row["shelf"]["frame"]
        run, turn, jump = at + 1, at + 2, at + 3
        base = {f: RB for f in range(run, max(jump + 4, 6826))}
        releases = {
            "inherited": {},
            "held-right": base,
            "relative": base | {turn: LB, jump: RB | A},
            "early": base | {run: LB, turn: RB | A},
            "long": base | {turn: LB, jump: RB | A, jump + 1: RB | A},
            "left": base | {turn: L, jump: RB | A},
            "both": base | {turn: R | L | B, jump: RB | A},
        }
        prefix = {date: pad for date, pad in starts[label].items() if date <= at}
        for release, pads in releases.items():
            edits = edits_only(prefix | pads, original)
            key = tuple(edits.items())
            if key not in seen:
                identifier = f"{label}-{release}"
                jobs[identifier], parents[identifier] = edits, row
                seen.add(key)
    assert len(jobs) <= 42
    return jobs, parents, chosen


def batch(label, end, jobs, budget, pinned):
    replay.CHECK = replay.END = end
    return replay.replay(label, "late", FIRST, jobs, budget, pinned)


def pin(leader, observations):
    movie = floor.movie_for("release", leader["case"])
    assert replay.changed_rows(MOVIE, movie) == sorted(leader["edits"])
    folder = OUT / "fceux-leader"
    if not folder.exists():
        subprocess.run([sys.executable, "-B", str(VERIFY), "--movie", str(movie), "--out", str(folder),
                        "--start", str(FIRST), "--end", str(END)], cwd=ROOT, check=True, stdout=sys.stderr,
                       env=dict(os.environ, QT_QPA_PLATFORM="minimal", SDL_VIDEODRIVER="dummy"))
    pinned, trace_hash = stairs.pinned(folder, movie, FIRST, END)
    assert pinned == observations[leader["case"]]
    selected = HERE / "candidates/late-corner-carry.fm2"
    selected.parent.mkdir(exist_ok=True)
    shutil.copyfile(movie, selected)
    return dict(movie=selected.relative_to(HERE).as_posix(), movie_sha256=floor.digest(movie),
                trace_sha256=trace_hash, matched_samples=len(pinned))


def compare(screen_only):
    pinned, sha = controls()
    bitmap = stairs.movie_pads(MOVIE)
    original = {date: replay.decode(bitmap[date - 1]) for date in range(FIRST, END + 1)}
    assert all(original[date] == RB for date in range(6800, 6815))
    jobs = wall_jumps(original)
    first, opening = batch("wall", SEARCH_END, jobs, 11_000, pinned)
    ranked = shelf_states({"control": {f: pinned[f] for f in range(FIRST, SEARCH_END + 1)}} | first)
    jobs["control"] = {}
    continuations, parents, chosen = shelf_carries(ranked, jobs, original)
    endings, summary = batch("release", END, continuations, 9_500, pinned)
    baseline = sample(END, pinned[END])
    results = []
    for case, rows in endings.items():
        footing = support(rows)
        assert footing == parents[case]["shelf"]
        end = sample(END, rows[END])
        results.append(dict(case=case, shelf=footing, end=end, edits=continuations[case],
                            late_control_gain_sixteenths=end["x16"] - baseline["x16"],
                            e311_gain_sixteenths=end["x16"] - REFERENCE))
    eligible = [row for row in results if row["end"]["live"] and row["end"]["raw"] == CAP
                and row["end"]["separation"] >= GAP]
    leader = max(eligible, key=lambda row: row["end"]["x16"], default=None)
    receipt = None
    if not screen_only and leader and leader["late_control_gain_sixteenths"] > 0:
        receipt = pin(leader, endings)
    floor.report(OUT / "all-results.json", results)
    return dict(control_trace_sha256=sha, control_movie_sha256=floor.digest(MOVIE),
                control_shelf=support(pinned), control_endpoint=baseline, openings=opening, releases=summary,
                distinct_shelves=len(ranked), sampled_roots=chosen, eligible_endpoints=len(eligible),
                strongest_shelf=ranked[:1], leader=leader, pinned_leader=receipt)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--screen-only", action="store_true", help="skip the independent FCEUX replay")
    result = compare(parser.parse_args().screen_only)
    print(json.dumps(result, indent=2))
