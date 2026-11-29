#!/usr/bin/env python3
"""Check 4-2 grounded source-pipe braking from pinned wide and remake poses."""

import argparse
import csv
from functools import cache
import json
import os
from pathlib import Path
import subprocess
import sys


ROOT = Path(__file__).resolve().parents[2]
EXPERIMENTS = ROOT / "experiments"
HERE = Path(__file__).resolve().parent
OUT = ROOT / "local/experiments/E289"
BRANCH, DEADLINE, END = 7151, 7161, 7940
TICKS, MOUTH, CAMERA_LIMIT, MAX_EXTRA = 16, (1348, 1356), 1216, 32
EXPECTED = {"remake": (1333.5, 1201), "wide": (1333.0, 1200)}
ENV = dict(os.environ, QT_QPA_PLATFORM="offscreen", SDL_VIDEODRIVER="dummy")

sys.path.insert(0, str(EXPERIMENTS / "E288-four-two-wide-clip-transfer"))
from compare import SEEDS, TOOLCHAIN, VERIFY, check, digest, game_state, read_point, samples

sys.path.insert(0, str(EXPERIMENTS / "E210-four-two-airborne-source-entry"))
from entry import movement, position
from model import RAW_MASKS, input_class, step


def input_classes():
    movement_classes, down_classes = {}, {}
    for mask in RAW_MASKS:
        target = down_classes if mask & 4 and not mask & 3 else movement_classes
        target.setdefault(input_class(mask, True, True), mask)
    assert set(down_classes) <= set(movement_classes)
    return tuple(movement_classes.items()), tuple(down_classes.items())


PLAIN, DOWN = input_classes()


@cache
def choices(state, latch=False):
    moves = {}
    for args, mask in DOWN if latch else PLAIN:
        after = step(state, *args)
        if after[0] >= 0:
            moves.setdefault(after, mask)
    return tuple(moves.items())


def camera(ram):
    return 256 * ram[0x71A] + ram[0x71C]


def control(name, rows):
    branch = rows[BRANCH]
    assert (position(branch) / TICKS, camera(branch)) == EXPECTED[name]
    for frame in range(BRANCH + 1, DEADLINE + 1):
        old, new = rows[frame - 1], rows[frame]
        assert tuple(old[a] for a in (0x0E, 0x1D, 0xCE, 0x490, 0x785, 0x723, 0x750, 0x751)) == (
            8, 0, 128, 255, 0, 0, 47, 0)
        assert new[0xCE] == 128 and new[0x6FC] in RAW_MASKS
        move = step(movement(old), *input_class(new[0x6FC], True, True))
        whole = position(new) // TICKS - position(old) // TICKS
        assert move == movement(new) and position(new) == position(old) + move[0]
        assert new[0x6FF] == whole and camera(new) == camera(old) + max(0, whole)
    assert rows[DEADLINE][0x0E] == 3
    return DEADLINE - BRANCH


def extra_pace(current, speed, separation):
    if speed >= TICKS:
        return None
    before = max(current, MOUTH[0] * TICKS)
    if (before + speed) // TICKS != before // TICKS:
        before = (before // TICKS + 1) * TICKS
    end_column = (before + speed) // TICKS
    extra = before - current
    if extra <= MAX_EXTRA and end_column <= MOUTH[1] and end_column - separation <= CAMERA_LIMIT:
        return extra
    return None


def fm2(mask):
    return "".join(button if mask & (1 << index) else "."
                   for index, button in enumerate("RLDUTSBA"))


@cache
def pace_possible(speed, current, remaining):
    # A grounded cap change can cut 40 to 24. Other braking above
    # walking speed, and acceleration, can change at most two units.
    if min(speed, 24) - 2 * remaining >= TICKS:
        return False
    ahead = 0
    for index in range(1, remaining):
        before_down = 15 + 2 * (remaining - index)
        stop_limit = 40 if before_down >= 24 else before_down
        ahead += min(40, speed + 2 * index, stop_limit)
    return current + ahead + MAX_EXTRA >= MOUTH[0] * TICKS


def scan(rows):
    branch = rows[BRANCH]
    x = position(branch)
    separation = x // TICKS - camera(branch)
    frontier = {(movement(branch), x): b""}
    observations, leaders, evaluations = [], [], 0
    for frame in range(BRANCH + 1, DEADLINE + 1):
        following, hits = {}, {}
        best_extra = None
        for (state, current), history in frontier.items():
            attempts = choices(state, latch=True)
            evaluations += len(attempts)
            for after, mask in attempts:
                end = current + after[0]
                extra = extra_pace(current, after[0], separation)
                if extra is not None:
                    best_extra = extra if best_extra is None else min(best_extra, extra)
                    if extra == 0:
                        hits.setdefault((end, after), history + bytes((mask,)))
            if frame == DEADLINE:
                continue
            moves = choices(state)
            evaluations += len(moves)
            for after, mask in moves:
                end = current + after[0]
                if end // TICKS - separation > CAMERA_LIMIT:
                    continue
                if not pace_possible(after[0], end, DEADLINE - frame):
                    continue
                following.setdefault((after, end), history + bytes((mask,)))
        assert len(following) <= 150_000 and evaluations <= 5_000_000, (frame, len(following), evaluations)
        observations.append(dict(frame=frame, states=len(frontier), entries=len(hits),
                                 extra_pixels=best_extra / TICKS if best_extra is not None else None))
        ranked = sorted(hits.items(), key=lambda item: (item[0][0] // TICKS, -item[0][0], -item[0][1][0]))
        distinct = {}
        for (end, after), history in ranked:
            distinct.setdefault(end, dict(frame=frame, x=end / TICKS, camera=end // TICKS - separation,
                                          raw_speed=after[0], force=after[1], pads=[fm2(pad) for pad in history]))
        leaders.extend(list(distinct.values())[:max(0, 2 - len(leaders))])
        frontier = following
    return dict(evaluations=evaluations, deadlines=observations, leaders=leaders)


def report():
    roots = check()
    runs = {}
    for name in EXPECTED:
        rows, trace_hash = samples(name, roots[name][0])
        checked = control(name, rows)
        runs[name] = dict(trace_sha256=trace_hash, checked_updates=checked,
                          start=read_point(BRANCH, rows[BRANCH]), **scan(rows))
    return runs


def candidate(leader):
    movie = SEEDS["wide"][0]
    lines = movie.read_bytes().splitlines(keepends=True)
    indexes = [index for index, row in enumerate(lines) if row.startswith(b"|")]
    for frame, pad in enumerate(leader["pads"], BRANCH + 1):
        index = indexes[frame - 1]
        row = lines[index].split(b"|")
        assert row[1] == b"0" and len(row[2]) == 8
        row[2] = pad.encode("ascii")
        lines[index] = b"|".join(row)
    return b"".join(lines)


def play(index, leader):
    OUT.mkdir(parents=True, exist_ok=True)
    path = OUT / f"wide-{index}.fm2"
    path.write_bytes(candidate(leader))
    subprocess.run([sys.executable, "-B", str(VERIFY), "--movie", str(path),
                    "--out", str(OUT / f"wide-{index}"), "--start", str(BRANCH), "--end", str(END)],
                   cwd=ROOT, env=ENV, check=True)


def witness(index, leader):
    folder = OUT / f"wide-{index}"
    movie = OUT / f"wide-{index}.fm2"
    assert movie.read_bytes() == candidate(leader)
    receipt = json.loads((folder / "validation.json").read_text())
    trace = folder / "trace.csv"
    assert receipt["status"] == "complete" and receipt["trace_sha256"] == digest(trace)
    assert receipt["hashes"]["movie"] == digest(movie)
    assert receipt["hashes"]["emulator"] == TOOLCHAIN["fceux"]["binary_sha256"]
    assert receipt["hashes"]["rom"] == TOOLCHAIN["baseline"]["rom_file_sha256"]
    with trace.open(newline="") as stream:
        rows = {int(row["frame"]): bytes.fromhex(row["ram_hex"]) for row in csv.DictReader(stream)}
    assert list(rows) == list(range(BRANCH, END + 1)) and all(len(ram) == 2048 for ram in rows.values())
    roots = check()
    wide, _ = samples("wide", roots["wide"][0])
    control_rows, _ = samples("remake", roots["remake"][0])
    assert rows[BRANCH] == wide[BRANCH]
    latch = next((frame for frame, ram in rows.items()
                  if game_state(ram)[:6] == (3, 1, 1, 3, 3, 2)), None)
    assert latch == leader["frame"]
    point = read_point(latch, rows[latch])
    assert (point["x"], point["camera"], point["saved_scroll"], point["speed"], point["force"]) == (
        leader["x"], leader["camera"], 0, leader["raw_speed"], leader["force"])
    descent = [ram for ram in rows.values() if game_state(ram)[:6] == (3, 1, 1, 3, 3, 2)]
    assert all(camera(ram) == leader["camera"] for ram in descent)
    destinations = sorted({tuple(ram[0x750:0x752]) for ram in descent})
    milestones = {}
    for label, state in (("warp_room", (3, 1, 1, 3, 8, 1, 47, 0)),
                         ("world_eight_pipe", (7, 0, 1, 3, 3, 1, 48, 0)),
                         ("playable_eight_one", (7, 0, 1, 3, 8, 1, 48, 0))):
        milestones[label] = next((frame for frame, ram in rows.items() if game_state(ram) == state), None)
    final_difference = max(frame for frame in range(latch, END + 1) if rows[frame] != control_rows[frame])
    rejoined = final_difference + 1 if final_difference < END else None
    return dict(index=index, movie_sha256=digest(movie), trace_sha256=digest(trace),
                pipe=point, descent_destinations=destinations, **milestones, full_ram_rejoin=rejoined)


def calibrated_finish(selected):
    folder = OUT / "finish-wide-0"
    movie = HERE / "candidates/wide-camera-entry.fm2"
    trace = folder / "trace.csv"
    receipt = json.loads((folder / "measurement.json").read_text())
    assert receipt["status"] == "complete" and receipt["full_completion"]
    assert receipt["settings"] == {"PAL": 0, "NewPPU": 0}
    assert receipt["trace_sha256"] == digest(trace)
    assert receipt["hashes"]["movie"] == digest(movie) == selected["movie_sha256"]
    assert receipt["hashes"]["emulator"] == TOOLCHAIN["fceux"]["binary_sha256"]
    assert receipt["hashes"]["rom"] == TOOLCHAIN["baseline"]["rom_file_sha256"]
    assert receipt["hashes"]["worker"] == digest(ROOT / "scripts/measure_timing.lua")
    events = receipt["events"]
    axe = events["axe_handler"]
    assert axe == events["victory_transition"] and receipt["published_convention_frame"] == axe + 1
    captures = {frame: digest(folder / f"frame-{frame}.png") for frame in range(axe, axe + 3)}
    return dict(displayed_axe=receipt["published_convention_frame"], underwater=receipt["underwater_ready_frame"],
                events=events, trace_sha256=receipt["trace_sha256"], captures=captures)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("screen", "play", "report"))
    parser.add_argument("--index", type=int, choices=(0, 1))
    args = parser.parse_args()
    runs = report()
    leaders = runs["wide"]["leaders"]
    if args.action == "play":
        if args.index is None or args.index >= len(leaders):
            parser.error("Select a qualifying wide entry.")
        play(args.index, leaders[args.index])
    else:
        evidence = dict(runs=runs)
        if args.action == "report":
            replays = [witness(index, leader) for index, leader in enumerate(leaders)]
            evidence["pinned_replays"] = replays
            evidence["full_timing"] = calibrated_finish(replays[0])
        print(json.dumps(evidence, indent=2))


if __name__ == "__main__":
    main()
