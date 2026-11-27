#!/usr/bin/env python3
"""Bound ordinary NES horizontal movement in the opening of 4-2."""

import csv
from functools import lru_cache
from hashlib import file_digest
import json
from pathlib import Path
import sys


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
OUT = ROOT / "local/experiments/E121"
MOVIE = ROOT / "experiments/E117-four-two-interleaved-source-brake/candidates/verified-standard-return.fm2"
MOVIE_SHA = "a98f40b4baf33cf0e1e7a2fe37c58f11009da2455edfb3aff21485c48f089834"
MODEL = ROOT / "experiments/E108-eight-four-final-acceleration-bound/model.py"
sys.path.insert(0, str(MODEL.parent))
from model import RAW_MASKS, input_class, step  # noqa: E402


FIRST, FLOOR, END = 6584, 6618, 6636
BUTTONS = "RLDUTSBA"
MAX_STATES, MAX_STEPS = 50_000, 30_000_000


def digest(path):
    with path.open("rb") as stream:
        return file_digest(stream, "sha256").hexdigest()


def ram_state(ram):
    speed = ram[0x57]
    return (speed if speed < 128 else speed - 256, ram[0x705], ram[0x700],
            ram[0x33], ram[0x45], bool(ram[0x703]), ram[0x783])


def position(ram):
    assert ram[0x400] % 16 == 0
    return (ram[0x6D] * 256 + ram[0x86]) * 16 + ram[0x400] // 16


def mask(raw):
    return "".join(button if raw & (1 << bit) else "." for bit, button in enumerate(BUTTONS))


def load_control():
    folder = OUT / "fceux-control-001"
    report = json.loads((folder / "validation.json").read_text())
    runtime = json.loads((ROOT / "toolchain.json").read_text())
    assert report["status"] == "complete"
    assert digest(MOVIE) == report["hashes"]["movie"] == MOVIE_SHA
    assert report["hashes"]["emulator"] == runtime["fceux"]["binary_sha256"]
    assert report["hashes"]["rom"] == runtime["baseline"]["rom_file_sha256"]
    assert report["hashes"]["worker"] == digest(ROOT / "experiments/E028-transition-discovery/replay.lua")
    assert report["hashes"]["driver"] == digest(ROOT / "experiments/E105-eight-four-nearer-fish/verify.py")
    trace = folder / "trace.csv"
    assert digest(trace) == report["trace_sha256"]
    with trace.open(newline="") as stream:
        ram = {int(row["frame"]): bytes.fromhex(row["ram_hex"]) for row in csv.DictReader(stream)}
    assert list(ram) == list(range(FIRST, 6684)) and all(len(a) == 2048 for a in ram.values())
    assert all(ram[f][0x1D] == 2 for f in range(FIRST, FLOOR))
    assert ram[FLOOR][0x1D] == 0 and ram[FLOOR][0xCE] == 176
    return report, ram


def validate_observed(ram):
    pads = [line.split("|")[2] for line in MOVIE.read_text().splitlines() if line.startswith("|")]
    for frame in range(FIRST + 1, END + 1):
        before, after = ram[frame - 1], ram[frame]
        assert all(a[0x0E] == 8 and a[0x490] == 255 and a[0x704] == 0 for a in (before, after))
        raw = sum(1 << bit for bit, char in enumerate(pads[frame - 1]) if char != ".")
        ground_before = before[0x1D] == 0
        launched = ground_before and after[0x1D] == 1
        expected = step(ram_state(before), *input_class(raw, ground_before, ground_before and not launched))
        assert expected == ram_state(after), (frame, expected, ram_state(after))
        assert position(after) == position(before) + expected[0], frame
    return END - FIRST


def options(grounded, can_jump):
    choices = {}
    for jump in (False, True) if can_jump else (False,):
        masks = RAW_MASKS if grounded and not jump else range(4)
        for raw in masks:
            arguments = input_class(raw, grounded, grounded and not jump)
            choices.setdefault((jump, arguments), raw | (128 if jump else 0))
    return tuple((jump, args, raw) for (jump, args), raw in choices.items())


OPTIONS = {(False, False): options(False, False), (True, True): options(True, True)}


@lru_cache(maxsize=100_000)
def advance(state, arguments):
    return step(state, *arguments)


@lru_cache(maxsize=None)
def remaining_motion(frame, raw_speed):
    speed = max(raw_speed, 0)
    motion = 0
    for following in range(frame + 1, END + 1):
        cap = 24 if following <= FLOOR else 40
        speed = min(cap, speed + 2)
        motion += speed
    return motion


def search(ram):
    nodes = {(ram_state(ram[FIRST]), False): (position(ram[FIRST]), None, b"")}
    target = position(ram[END])
    history, transitions, discarded = [], 0, 0
    for f in range(FIRST + 1, END + 1):
        candidates = {}
        for (current, jumped), (x, launch, masks) in nodes.items():
            grounded = f > FLOOR and not jumped
            for jump, arguments, raw in OPTIONS[grounded, grounded]:
                after = advance(current, arguments)
                transitions += 1
                key = (after, jumped or jump)
                dx = x + after[0]
                if dx + remaining_motion(f, after[0]) < target:
                    discarded += 1
                    continue
                saved = candidates.get(key)
                if saved is None or saved[0] < dx:
                    candidates[key] = (dx, f if jump else launch, masks + bytes((raw,)))
        assert len(candidates) <= MAX_STATES and transitions <= MAX_STEPS, (f, len(candidates), transitions)
        nodes = candidates
        (state, _), (best, launch, _) = max(nodes.items(), key=lambda item: item[1][0])
        observed = position(ram[f])
        assert best >= observed
        history.append(dict(frame=f, actual_x=observed / 16, model_x=best / 16, raw_speed=state[0],
                            lead=(best - observed) / 16, launch=launch, states=len(nodes)))
    ranked = sorted(nodes.values(), key=lambda entry: entry[0], reverse=True)
    leaders = {}
    for x, launch, pads in ranked:
        if x > target:
            leaders.setdefault(launch, dict(launch=launch, x=x / 16, inputs=[mask(b) for b in pads]))
    return dict(transitions=transitions, discarded=discarded, frames=history, lead_paths=list(leaders.values()))


def main():
    report, ram = load_control()
    checked = validate_observed(ram)
    outcome = search(ram)
    return dict(hashes=report["hashes"], control_trace_sha256=report["trace_sha256"],
                model_sha256=digest(MODEL), validated_updates=checked, **outcome)


if __name__ == "__main__":
    print(json.dumps(main(), indent=2))
