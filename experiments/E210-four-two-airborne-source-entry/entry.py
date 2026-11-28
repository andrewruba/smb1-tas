#!/usr/bin/env python3
"""Bound the mixed land and air approach to the NES 4-2 source pipe."""

import argparse
import csv
from functools import lru_cache
from itertools import product
import json
from pathlib import Path
import sys


ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "experiments/E108-eight-four-final-acceleration-bound"))
from model import CHOICES, RAW_MASKS, digest, input_class, step


OUT = ROOT / "local/experiments/E210"
TRACE = ROOT / "local/experiments/E122/fceux-retimed-roof-001"
MOVIE = ROOT / "experiments/E122-four-two-facing-clip-exit/candidates/world-eight-7711.fm2"
START, DEADLINE, CONTROL_LATCH = 7152, 7160, 7161
LEFT_EDGE = 1348 * 16
KNOWN_LIMIT = 21_372
STATE_LIMIT, TRANSITION_LIMIT = 500_000, 30_000_000
LATCH_CHOICES = tuple(dict.fromkeys(
    input_class(raw, before_ground, on_ground)
    for raw, before_ground, on_ground in product(RAW_MASKS, (False, True), (False, True))
    if raw & 4 and (not before_ground or not raw & 3)
))


def movement(ram):
    return (int.from_bytes(ram[0x57:0x58], signed=True), ram[0x705], ram[0x700], ram[0x33],
            ram[0x45], bool(ram[0x703]), ram[0x783])


def position(ram):
    assert ram[0x0400] % 16 == 0
    return 16 * (256 * ram[0x6D] + ram[0x86]) + ram[0x0400] // 16


def controls():
    trace_path = TRACE / "trace.csv"
    report = json.loads((TRACE / "validation.json").read_text())
    runtime = json.loads((ROOT / "toolchain.json").read_text())
    assert report["status"] == "complete" and report["trace_sha256"] == digest(trace_path)
    assert report["hashes"]["movie"] == digest(MOVIE)
    assert report["hashes"]["rom"] == runtime["baseline"]["rom_file_sha256"]
    assert report["hashes"]["emulator"] == runtime["fceux"]["binary_sha256"]
    with trace_path.open(newline="") as stream:
        states = {int(row["frame"]): bytes.fromhex(row["ram_hex"]) for row in csv.DictReader(stream)
                  if START <= int(row["frame"]) <= CONTROL_LATCH}
    for frame in range(START + 1, CONTROL_LATCH + 1):
        prior, current = states[frame - 1], states[frame]
        assert prior[0x0490] == 255 and prior[0x0704] == 0
        pad = current[0x06FC]
        before_ground = prior[0x001D] == 0
        fresh_jump = bool(pad & ~prior[0x000D] & 128)
        expected = step(movement(prior), *input_class(pad, before_ground, before_ground and not fresh_jump))
        assert movement(current) == expected
        assert position(current) - position(prior) == expected[0]
    latch = states[CONTROL_LATCH]
    assert (latch[0x000E], latch[0x0750], latch[0x0751], latch[0x06FF]) == (3, 47, 0, 0)
    assert LEFT_EDGE <= position(latch) < 1357 * 16
    return dict(trace_sha256=report["trace_sha256"], matched_updates=CONTROL_LATCH - START,
                source_pipe_frame=CONTROL_LATCH, source_pipe_x=position(latch) / 16)


@lru_cache(maxsize=110_000)
def options(state, latch):
    inputs = LATCH_CHOICES if latch else CHOICES
    return tuple(dict.fromkeys(step(state, *choice) for choice in inputs))


def screen():
    frontier = {(40, force, 40, face, 1, True, timer): 0
                for force, face, timer in product(range(256), range(4), range(11))}
    batches, transitions = [], 0
    for frame in range(START + 1, DEADLINE + 1):
        needed = None
        following = {}
        for state, covered in frontier.items():
            attempts = options(state, True)
            transitions += len(attempts)
            for after in attempts:
                speed = after[0]
                if speed >= 16:
                    continue
                # A nonnegative last speed must remain in the same integer
                # X column. A negative speed can enter from farther east.
                required = LEFT_EDGE - covered - min(speed, 0)
                if needed is None or required < needed:
                    needed = required
            if frame < DEADLINE:
                advances = options(state, False)
                transitions += len(advances)
                for after in advances:
                    distance = covered + after[0]
                    if distance > following.get(after, -1000):
                        following[after] = distance
        assert len(following) <= STATE_LIMIT and transitions <= TRANSITION_LIMIT, (frame, len(following), transitions)
        batches.append(dict(frame=frame, preceding_states=len(frontier),
                            minimum_initial_x=None if needed is None else needed / 16,
                            exceeds_best_clip_bound=None if needed is None else needed > KNOWN_LIMIT))
        frontier = following
    return dict(control=controls(), maximum_start_from_clip=KNOWN_LIMIT / 16,
                transitions=transitions, results=batches)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("step", choices=("check", "screen"))
    args = parser.parse_args()
    if args.step == "check":
        print(json.dumps(controls(), indent=2))
        return
    OUT.mkdir(parents=True, exist_ok=True)
    report = screen()
    (OUT / "bound.json").write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
