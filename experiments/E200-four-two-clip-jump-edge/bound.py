#!/usr/bin/env python3
"""Bound ordinary movement from the observed 4-2 clip exit supports."""

import csv
from functools import cache
from itertools import product
import json
import sys

from scout import LAUNCHES, OUT, ROOT, SEEDS, digest


sys.path.insert(0, str(ROOT / "experiments/E108-eight-four-final-acceleration-bound"))
from model import CHOICES, input_class, step  # noqa: E402


CAP = 40
CHECKPOINT = 6843
TARGET = 9026
EARLIEST_SUPPORT = 6813
MAX_TOTAL_TRANSITIONS = 1_000_000
MAX_STATES = 100_000
CONTROL = ROOT / "local/experiments/E122/fceux-ranked-approach-001"


def rows(path):
    with path.open(newline="") as stream:
        yield from csv.DictReader(stream)


def position(ram):
    assert ram[0x400] % 16 == 0
    return 16 * (256 * ram[0x6D] + ram[0x86]) + ram[0x400] // 16


def camera(ram):
    return 256 * ram[0x71A] + ram[0x71C]


def movement(ram):
    speed = int.from_bytes(ram[0x57:0x58], signed=True)
    return (speed, ram[0x705], ram[0x700], ram[0x33], ram[0x45], bool(ram[0x703]), ram[0x783])


@cache
def relaxed_motion(speed, updates):
    return sum(min(CAP, max(0, speed) + 2 * update) for update in range(1, updates + 1))


@cache
def steps(state):
    return tuple(dict.fromkeys(step(state, *choice) for choice in CHOICES))


def verify_control():
    report = json.loads((CONTROL / "validation.json").read_text())
    trace = CONTROL / "trace.csv"
    assert report["status"] == "complete" and report["trace_sha256"] == digest(trace)
    assert report["hashes"]["movie"] == SEEDS["wider"]
    saved = {int(row["frame"]): bytes.fromhex(row["ram_hex"]) for row in rows(trace)
             if 6814 <= int(row["frame"]) <= CHECKPOINT}
    for frame in range(6815, CHECKPOINT + 1):
        previous, current = saved[frame - 1], saved[frame]
        assert all(ram[0x0E] == 8 and ram[0x490] == 255 and ram[0x704] == 0 for ram in (previous, current))
        pad = current[0x6FC]
        ground = previous[0x1D] == 0
        jump = ground and bool(pad & ~previous[0x0D] & 128)
        expected = step(movement(previous), *input_class(pad, ground, ground and not jump))
        assert expected == movement(current) and position(current) == position(previous) + expected[0], frame
    return report["trace_sha256"], len(saved) - 1


def support_scout():
    counts, retained = {}, {}
    for seed, launch in product(SEEDS, LAUNCHES):
        label = f"{seed}-{launch}"
        folder = OUT / f"{label}-001"
        report_path = folder / "run.json"
        report = json.loads(report_path.read_text())
        assert report["status"] == "complete" and report["counters"]["control_replays"] == 1
        trace_path = folder / "milestones.csv"
        assert digest(trace_path) == report["outputs_sha256"]["milestones.csv"]
        states = [row for row in rows(trace_path) if row["episode_id"] != "baseline"]
        approach = []
        for row in states:
            frame = int(row["frame"])
            ram = bytes.fromhex(row["ram_hex"])
            xpos, cam, state = position(ram), camera(ram), movement(ram)
            assert frame >= EARLIEST_SUPPORT
            offset = (xpos + relaxed_motion(state[0], max(0, ram[0x785] - 1))) // 16 - cam
            projected = xpos + relaxed_motion(state[0], CHECKPOINT - frame)
            if offset >= 132:
                approach.append((xpos, frame, projected))
                if projected >= TARGET:
                    assert ram[0x490] == 255 and ram[0x704] == 0
                    episode = row["episode_id"]
                    retained.setdefault((frame, xpos, cam, state, ram[0x785]),
                                        (label, episode, report["candidate_sha256"][f"{episode}.fm2"]))
        counts[label] = dict(changed=report["distinct_movie_count"] - 1, upper_supports=len(states),
                             optimistic_max_x=max((x[2] / 16 for x in approach), default=None),
                             manifest_sha256=digest(report_path), milestones_sha256=digest(trace_path))
    return counts, retained


def search(frame, xpos, state, remaining_budget):
    frontier = {state: xpos}
    # Seed the search with an attainable path in the relaxed model.
    best, greedy = xpos, state
    transitions = 0
    for _ in range(frame + 1, CHECKPOINT + 1):
        options = steps(greedy)
        transitions += len(options)
        greedy = max(options, key=lambda candidate: candidate[:2])
        best += greedy[0]

    for following in range(frame + 1, CHECKPOINT + 1):
        active = {}
        for previous, x in frontier.items():
            options = steps(previous)
            transitions += len(options)
            assert transitions <= remaining_budget
            for current in options:
                moved = x + current[0]
                remaining = CHECKPOINT - following
                if current[0] == CAP:
                    best = max(best, moved + CAP * remaining)
                elif following == CHECKPOINT:
                    best = max(best, moved)
                elif moved + relaxed_motion(current[0], remaining) > best:
                    active[current] = max(moved, active.get(current, moved))
        assert len(active) <= MAX_STATES
        frontier = active
        if not frontier:
            break
    return best, transitions


def main():
    trace_sha, checked_updates = verify_control()
    batches, retained = support_scout()
    assert 1 <= len(retained) <= 24
    starts, explored = [], 0
    for (frame, xpos, cam, state, timer), (batch, episode, movie_hash) in retained.items():
        bound, transitions = search(frame, xpos, state, MAX_TOTAL_TRANSITIONS - explored)
        explored += transitions
        starts.append(dict(batch=batch, episode=episode, frame=frame, x=xpos / 16, camera=cam,
                           speed=state[0], force=state[1], side_timer=timer, modeled_x=bound / 16,
                           reaches_required_x=bound >= TARGET, movie_sha256=movie_hash))
    output = dict(control_trace_sha256=trace_sha, control_observations=checked_updates,
                  modeled_transitions=explored, batches=batches, starts=starts)
    (OUT / "bound.json").write_text(json.dumps(output, indent=2) + "\n")
    print(f"{len(starts)} starts, {explored} modeled transitions")


if __name__ == "__main__":
    main()
