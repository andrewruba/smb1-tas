#!/usr/bin/env python3
"""Bound ordinary acceleration from the earlier 4-2 running support."""

import csv
from functools import cache
import json
import sys

from nudge import HERE, OUT, ROOT, digest

sys.path.insert(0, str(ROOT / "experiments/E108-eight-four-final-acceleration-bound"))
from model import CHOICES, input_class, step  # noqa: E402


START, CHECKPOINT = 6813, 6843
CAP = 40
REQUIRED_X = 564.125
MAX_STATES, MAX_TRANSITIONS = 350_000, 35_000_000
MOVIE = HERE / "candidates/early-floor-transfer.fm2"


def position(ram):
    assert ram[0x400] % 16 == 0
    return 16 * (256 * ram[0x6D] + ram[0x86]) + ram[0x400] // 16


def movement(ram):
    raw = ram[0x57]
    return (raw if raw < 128 else raw - 256, ram[0x705], ram[0x700], ram[0x33], ram[0x45],
            bool(ram[0x703]), ram[0x783])


def verify():
    folder = OUT / "fceux-transfer-001"
    report = json.loads((folder / "validation.json").read_text())
    runtime = json.loads((ROOT / "toolchain.json").read_text())
    trace = folder / "trace.csv"
    assert report["status"] == "complete" and digest(trace) == report["trace_sha256"]
    assert digest(MOVIE) == report["hashes"]["movie"]
    assert report["hashes"]["emulator"] == runtime["fceux"]["binary_sha256"]
    assert report["hashes"]["rom"] == runtime["baseline"]["rom_file_sha256"]
    with trace.open(newline="") as stream:
        frames = {int(row["frame"]): bytes.fromhex(row["ram_hex"]) for row in csv.DictReader(stream)
                  if START <= int(row["frame"]) <= CHECKPOINT}
    for frame in range(START + 1, CHECKPOINT + 1):
        before, after = frames[frame - 1], frames[frame]
        assert all(ram[0x0E] == 8 and ram[0x490] == 255 and ram[0x704] == 0 for ram in (before, after))
        ground = before[0x1D] == 0
        pad = after[0x6FC]
        launched = ground and bool(pad & ~before[0x0D] & 128)
        expected = step(movement(before), *input_class(pad, ground, ground and not launched))
        assert expected == movement(after) and position(after) == position(before) + expected[0], frame
    return frames[START], position(frames[CHECKPOINT]), report["trace_sha256"]


@cache
def increment(speed, updates):
    return sum(min(CAP, max(speed, 0) + 2 * i) for i in range(1, updates + 1))


@cache
def options(state):
    return tuple(dict.fromkeys(step(state, *choice) for choice in CHOICES))


def search(initial, incumbent):
    frontier = {movement(initial): position(initial)}
    transitions, layers = 0, []
    best = incumbent
    for frame in range(START + 1, CHECKPOINT + 1):
        following = {}
        for state, x in frontier.items():
            next_states = options(state)
            transitions += len(next_states)
            for after in next_states:
                advanced = x + after[0]
                if after[0] == CAP:
                    best = max(best, advanced + CAP * (CHECKPOINT - frame))
                elif frame == CHECKPOINT:
                    best = max(best, advanced)
                elif advanced + increment(after[0], CHECKPOINT - frame) > best:
                    following[after] = max(advanced, following.get(after, advanced))
        assert len(following) <= MAX_STATES and transitions <= MAX_TRANSITIONS
        layers.append(dict(frame=frame, states=len(following), maximum_projected_x=best / 16))
        frontier = following
        if not frontier:
            break
    return best / 16, transitions, layers


def main():
    initial, actual, trace_sha = verify()
    upper, transitions, layers = search(initial, actual)
    print(json.dumps(dict(model_sha256=digest(ROOT / "experiments/E108-eight-four-final-acceleration-bound/model.py"),
                          source_trace_sha256=trace_sha, verified_updates=CHECKPOINT - START,
                          initial_x=position(initial) / 16, initial_movement=movement(initial),
                          actual_x=actual / 16, upper_x=upper, required_x=REQUIRED_X,
                          transitions=transitions, layers=layers), indent=2))


if __name__ == "__main__":
    main()
