#!/usr/bin/env python3
"""Carry the pinned E480 running release through the stock NES pipes."""

import argparse
from importlib.util import module_from_spec, spec_from_file_location
from itertools import product
import json
from pathlib import Path


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
OUT = ROOT / "local/experiments/E481"
E480 = HERE.parent / "E480-four-two-stacked-release-jump"
MOVIE = E480 / "candidates/stacked-running-launch.fm2"
PIN = OUT.parent / "E480/fceux-a1-6941-prep2"
SOURCE_FRAME = 7146


def load_module(name, relative_path):
    spec = spec_from_file_location(name, HERE.parent / relative_path)
    module = module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


compose = load_module("e481_compose", "E463-four-two-stacked-shore-vine/compose.py")
early = load_module("e481_early", "E460-four-two-early-tall-pipe-descent/early.py")
carry, recovery = compose.carry, early.recovery
FIRST, SHORE, END, DEADLINE = compose.FIRST, compose.SHORE, compose.END, compose.DEADLINE


def original():
    ram, sha = carry.pin_samples(MOVIE, PIN)
    proof = carry.load(E480 / "evidence.json")["pin"]
    assert (sha, carry.digest(MOVIE)) == (proof["trace_sha256"], proof["movie_sha256"])
    native_trace = OUT.parent / "E480/carry/trace.csv"
    assert carry.digest(native_trace) == carry.load(E480 / "evidence.json")["carry"]["trace_sha256"]
    matched = {f: sample for name, f, sample in compose.coast.rows(native_trace)
               if name == "a1-6941-prep2" and FIRST <= f <= SHORE}
    assert matched == {f: ram[f] for f in range(FIRST, SHORE + 1)}
    start = ram[FIRST]
    assert (carry.x16(start), start[0xCE], start[0x57], carry.camera(start), start[0x1D]) == (15561, 153, 40, 841, 0)
    return ram, dict(movie_sha256=proof["movie_sha256"], trace_sha256=sha, matching_native_samples=len(matched))


def plans():
    pairs = (
        (7058, 30, 7098, 19), (7058, 30, 7098, 20), (7058, 30, 7098, 21),
        (7058, 31, 7099, 20), (7059, 29, 7098, 20), (7059, 29, 7099, 20),
        (7059, 30, 7099, 19), (7060, 29, 7100, 18), (7060, 29, 7100, 20),
        (7061, 29, 7100, 18), (7061, 29, 7101, 18),
    )
    return {compose.schedule_id(vine, near, far, n, t): (vine, near, far, n, t)
            for vine, (near, n, far, t) in product((7005, 7006), pairs)}


def inspect(tape, tall):
    observed = compose.summarize(tape)
    before, after = (tape[f] for f in (tall - 1, tall))
    fresh_tall = compose.live(after) and before[0x1D] == 0 and before[0xCE] == 112 and after[0x9F] >= 128
    ordered = {f: early.contact.point(f, tape[f]) for f in (tall - 1, tall, 7112, SOURCE_FRAME, 7152, DEADLINE)}
    source = observed["source_top"]
    coast = [f for f in range(FIRST + 1, 7153) if carry.x16(tape[f]) - carry.x16(tape[f - 1]) != 40]
    return dict(vine=observed["vine"], plant=observed["first_source_plant"], near=observed["near_top"],
                fresh_tall=fresh_tall, source=source, first_below_cap=coast[0] if coast else None,
                reroute=observed["reroute"], points=ordered)


def rank(row):
    return (row["source"] is not None, row["plant"] is None, row["vine"] is not None,
            row["first_below_cap"] is None, row["points"][7152]["x16"])


def ordered_states(schedules, rows, reports):
    distinct = {}
    for name in sorted(reports, key=lambda name: rank(reports[name]), reverse=True):
        r = reports[name]
        tape = rows[name]
        if schedules[name][2] > 7099 or r["first_below_cap"] is not None or not r["fresh_tall"] or r["plant"]:
            continue
        start = tape[SOURCE_FRAME]
        if carry.signed(start[0x9F]) < 0 or start[0x1D] == 0:
            continue
        state = recovery.state(start)
        distinct.setdefault(state, name)
    recovery.FIRST, recovery.MAX_ADVANCES = SOURCE_FRAME, 6_000_000
    recovery.future_reach = early.contact.foot_reach
    results = {}
    for state, name in list(distinct.items())[:2]:
        tape = rows[name]
        terrain = recovery.terrain(tape[SOURCE_FRAME])
        collision = recovery.collision_model(terrain)
        assert all(not tape[f][0x3a1] and not tape[f][0x723] and recovery.terrain(tape[f]) == terrain
                   for f in range(SOURCE_FRAME, DEADLINE + 1))
        assert all(recovery.check_pair(tape[f - 1], tape[f], collision) is not None
                   for f in range(SOURCE_FRAME + 1, DEADLINE + 1))
        results[name] = recovery.screen({state: name}, collision)
    return dict(eligible=len(distinct), checked=results)


def run(check_ordered, pin):
    OUT.mkdir(parents=True, exist_ok=True)
    _, control = original()
    compose.OUT, compose.MOVIE, compose.original = OUT, MOVIE, original
    schedules = plans()
    rows, receipt = compose.batch("grid", {name: compose.inputs(*params) for name, params in schedules.items()},
                                  not (OUT / "grid").exists())
    assert len(schedules) <= 22 and receipt["counters"]["emulated_frames"] <= 12_000
    reports = {name: inspect(tape, schedules[name][2]) for name, tape in rows.items()}
    winner = max(reports, key=lambda name: rank(reports[name]))
    pinned = None
    if pin and reports[winner]["source"] is not None:
        compose.HERE = HERE
        tape = OUT / "grid/candidates" / f"{winner}.fm2"
        manifest = carry.load(OUT / "grid/run.json")
        assert carry.digest(tape) == manifest["candidate_sha256"][tape.name]
        pinned = compose.pinned(winner, tape, rows[winner], "pin", latch=False, retain=True)
    compact = dict(parent=control, native=receipt, reports=reports, winner=winner, pin=pinned)
    if check_ordered:
        compact["ordered"] = ordered_states(schedules, rows, reports)
    return compact


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--ordered", action="store_true")
    parser.add_argument("--pin", action="store_true")
    args = parser.parse_args()
    print(json.dumps(run(args.ordered, args.pin), indent=2))
