#!/usr/bin/env python3
"""Compare all inherited force residues from E400's early roof landing."""

import argparse
import importlib.util
import json
from pathlib import Path
import sys


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
EXPERIMENTS = HERE.parent
LOCAL = ROOT / "local/experiments"
MOVIE = EXPERIMENTS / "E400-four-two-west-pipe-lip-jump/candidates/west-lip-zero-roof.fm2"
MOVIE_SHA = "74f310f4336cde861f95d5bb63f4d22ce91131b5a8644aff700fab7f86025a28"
TRACE_SHA = "ea8f60773008b3de4ba206931b5752214d87c8e693b1b58182c9bcd1898008d2"
E311 = EXPERIMENTS / "E311-four-two-native-remake-start/candidates/remake-from-r000.fm2"
FLOOR = LOCAL / "E400/floor-001/candidates/hold32-7484.fm2"
FIRST, LAST, RELEASE = 7268, 7546, 7630
START_MOTION = (40, 140, 40, 1, 1, True, 0)


def load_module(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


archive = load_module("archive_e397", EXPERIMENTS / "E397-four-two-archived-roof-roots/roots.py")
stairs = load_module("stairs_e310", EXPERIMENTS / "E310-four-two-early-main-roof/stairs.py")
roof = archive.turn.roof


def inputs(movie):
    return tuple(line for line in movie.read_text().splitlines() if line.startswith("|"))


def raw_pad(line):
    return sum(1 << bit for bit, field in enumerate(line.split("|")[2]) if field != ".")


def pinned_arrival():
    assert archive.digest(MOVIE) == MOVIE_SHA
    original = inputs(MOVIE)
    samples = {}
    receipts = []
    controls = (
        ("E311/fceux-transfer-001", E311, FIRST - 1, 7473),
        ("E400/fceux-hold32-7484-001", FLOOR, 7473, 7520),
        ("E400/fceux-roof-2-001", MOVIE, 7520, LAST),
    )
    for label, movie, lo, hi in controls:
        assert inputs(movie)[:hi] == original[:hi], label
        current, sha = stairs.pinned(LOCAL / label, movie, lo, hi)
        assert all(samples[f] == row for f, row in current.items() if f in samples), label
        samples.update(current)
        receipts.append(dict(archive=label, movie_sha256=archive.digest(movie), trace_sha256=sha,
                             first=lo, last=hi))
    assert receipts[-1]["trace_sha256"] == TRACE_SHA
    assert list(samples) == list(range(FIRST - 1, LAST + 1))
    pads = {f: raw_pad(original[f - 1]) for f in range(FIRST, LAST + 1)}
    assert all(pads[f] == samples[f][0x6FC] for f in pads)
    x, motion, *pose = archive.turn.corner.pose(samples[LAST])
    assert x == 757 * 16 + 1 and motion == START_MOTION and pose == [0, 32, 0, 0, 56, 255]
    assert samples[LAST][0x70A] == 144
    signature = archive.jump.envelope.falls.signature
    assert signature(56) == signature(0)
    arrival = dict(frame=LAST, x=x / 16, camera=samples[LAST][0x71A] * 256 + samples[LAST][0x71C],
                   y=32, y_fraction=56, fall=144, phase=0, motion=motion)
    assert arrival["camera"] == 645
    return samples, pads, x, motion, dict(movie=str(MOVIE.relative_to(ROOT)), arrival=arrival, archives=receipts)


def move(motion, before, after, pad):
    grounded = before[0x1D] == 0
    launched = grounded and after[0x1D] == 1
    return roof.advance(motion, roof.input_class(pad, grounded, grounded and not launched))


def preparation(samples, pads):
    baseline = {f: archive.turn.corner.pose(ram)[:2] for f, ram in samples.items()}
    start = next(f for f in range(FIRST - 1, LAST + 1)
                 if all(baseline[g][1][0] == baseline[g][1][2] == 40 for g in range(f, LAST + 1)))
    assert start == FIRST
    choices = {}
    for f in range(start + 1, LAST + 1):
        before, after = samples[f - 1], samples[f]
        x, current = baseline[f - 1]
        next_x, next_motion = baseline[f]
        assert next_x - x == 40 and move(current, before, after, pads[f]) == next_motion, f
        assert all((ram[0x0E], ram[0x490] & 1, ram[0x704], ram[0x747], ram[0x785], ram[0x3A1])
                   == (8, 1, 0, 0, 0, 0) for ram in (before, after)), f
        if (before[0x1D] in (1, 2) and current[2:5] == (40, 1, 1)
                and before[0x490] == after[0x490] == 255 and pads[f] in (64, 65, 192, 193)):
            changed = move(current, before, after, pads[f] ^ 1)
            delta = -228 if pads[f] & 1 else 228
            assert (changed[0], changed[2:], changed[1]) == (next_motion[0], next_motion[2:], (next_motion[1] + delta) % 256)
            choices[f] = delta

    # At equal residue keep a shortest equivalent prefix, preferring
    # later edits on ties. Every selected combination is checked below.
    residues = {START_MOTION[1]: ()}
    for frame, delta in reversed(choices.items()):
        for force, path in tuple(residues.items()):
            goal = (force + delta) % 256
            candidate = (frame,) + path
            if goal not in residues or len(candidate) < len(residues[goal]):
                residues[goal] = candidate

    checks = 0
    for expected, path in residues.items():
        changed = set(path)
        x, motion = baseline[start]
        for f in range(start + 1, LAST + 1):
            raw = pads[f] ^ int(f in changed)
            motion = move(motion, samples[f - 1], samples[f], raw)
            x += motion[0]
            wanted_x, wanted = baseline[f]
            assert (x, motion[0], motion[2:]) == (wanted_x, wanted[0], wanted[2:]), (f, expected)
            checks += 1
        assert motion[1] == expected, (motion, expected)
    return dict(cap_anchor=start, last=LAST, eligible_toggles=len(choices), first_toggle=min(choices),
                last_toggle=max(choices), toggle_deltas={f: choices[f] for f in choices},
                represented_residues=len(residues), max_edits=max(map(len, residues.values())),
                checked_phase_updates=checks, preparations=residues)


def report():
    samples, pads, x, motion, receipt = pinned_arrival()
    prep = preparation(samples, pads)
    print(f"Verified {prep['eligible_toggles']} cap toggles and {prep['represented_residues']} button-supported residues.",
          flush=True, file=sys.stderr)
    _, tiles, controls = archive.first.prelock.controls()
    goals, fall = archive.zero.backwards(tiles)
    assert list(goals) == [RELEASE] and len(goals[RELEASE]) == 56
    seed = {}
    for force in range(0, 256, 4):
        force_motion = motion[:1] + (force,) + motion[2:]
        changes = prep["preparations"].get(force)
        seed[x, force_motion] = dict(movie=str(MOVIE.relative_to(ROOT)), movie_sha256=MOVIE_SHA,
                                     force=force, preparation=changes, button_supported=changes is not None)
    result = archive.search(0, goals, {(0, LAST): seed}, x)
    return dict(witness=receipt, preparation=prep, controls=controls, fall_gates=fall, forward=result)


def compact(result):
    prep = result["preparation"]
    ranges = []
    for f, delta in prep["toggle_deltas"].items():
        if ranges and ranges[-1]["last"] == f - 1 and ranges[-1]["delta"] == delta:
            ranges[-1]["last"] = f
        else:
            ranges.append(dict(first=f, last=f, delta=delta))
    prep = {k: v for k, v in prep.items() if k not in ("preparations", "toggle_deltas")}
    prep["eligible_toggle_ranges"] = ranges
    prep["minimum_button_changes"] = {force: len(path) for force, path in result["preparation"]["preparations"].items()}
    forward = {k: v for k, v in result["forward"].items() if k != "earliest_archived_supports"}
    return result | dict(preparation=prep, forward=forward)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--full", action="store_true")
    options = parser.parse_args()
    result = report()
    print(json.dumps(result if options.full else compact(result), sort_keys=True, indent=2))
