#!/usr/bin/env python3
"""Match ground steering from the earliest pinned 4-2 roof support."""

import argparse
import importlib.util
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
OUT = ROOT / "local/experiments/E371"
early_search = ROOT / "experiments/E362-four-two-earlier-ground-phase-overlap/phases.py"
spec = importlib.util.spec_from_file_location("first_roof_steering", early_search)
phases = importlib.util.module_from_spec(spec)
spec.loader.exec_module(phases)
prelock, turn, roof, jump = phases.prelock, phases.turn, phases.roof, phases.jump
FIRST, OLD_FIRST = 7546, 7560
FRACTION = 168
WEST_SUPPORT = (768 - 12) * 16
MOTION_CAP, WIDTH_CAP, TIME_CAP = 60_000_000, 450_000, 120
full_masks = phases.masks


def support():
    source = ROOT / "experiments/E310-four-two-early-main-roof"
    archive = ROOT / "local/experiments/E310/fceux-pilot-001"
    movie = source / "candidates/early-main-roof.fm2"
    samples, poses, sha = prelock.control(archive, movie, FIRST - 1, prelock.LOCK)
    compact = json.loads((source / "evidence.json").read_text())
    assert (sha, roof.digest(movie)) == (compact["pilot_trace_sha256"], compact["pilot_movie_sha256"])
    root = poses[FIRST]
    assert poses[FIRST - 1].state == 1 and root.state == 0
    assert (root.x, root.y, root.fraction, root.force, root.vy, root.fall) == (757 * 16 + 1, 32, FRACTION, 0, 0, 144)
    assert root.motion == (40, 124, 40, 1, 1, True, 0)
    assert all((pose.y, pose.state, pose.fraction) == (32, 0, FRACTION)
               for date, pose in poses.items() if date >= FIRST)
    assert prelock.jump.descent.warp_locked(samples[prelock.LOCK])
    assert prelock.wall.solid(768, 64) and not prelock.wall.solid(767, 64)
    assert root.x >= WEST_SUPPORT
    assert jump.envelope.falls.signature(FRACTION) == jump.envelope.falls.signature(248)
    source_height = len(jump.envelope.force_profile(FRACTION))
    assert source_height == len(jump.envelope.force_profile(248)) == 28
    return root, dict(movie_sha256=roof.digest(movie), trace_sha256=sha, frame=FIRST, x=root.x / 16,
                      motion=root.motion, fraction=FRACTION, comparison_fraction=248, pipe_height_updates=source_height,
                      pinned_prefix_updates=prelock.LOCK - FIRST + 1, support_left_x=WEST_SUPPORT / 16)


def roof_masks(targets):
    possible, arrivals = full_masks(targets)
    for date, masks in possible.items():
        last_loss = phases.pace(date) - WEST_SUPPORT
        assert last_loss >= 0
        supported = (1 << (last_loss + 1)) - 1
        possible[date] = {raw: bits & supported for raw, bits in masks.items()}
    return possible, arrivals


def screen():
    stock, tiles, controls = prelock.controls()
    early, checked = support()
    prior, fixed, registered = phases.roots()
    assert early.x + (OLD_FIRST - FIRST) * jump.CAP == phases.X
    assert early.x + (prelock.FIRST - FIRST) * jump.CAP == stock.x
    exclusions = {OLD_FIRST: {(phases.X, motion) for motion in prior},
                  prelock.FIRST: {(stock.x, stock.motion)}, prelock.LOCK: fixed}
    exact, falls = phases.grounded.backward_falls(tiles)
    assert sum(map(len, exact.values())) == 944
    phases.FIRST, phases.X = FIRST, early.x
    phases.MOVEMENT, phases.WIDTH, phases.SECONDS = MOTION_CAP, WIDTH_CAP, TIME_CAP
    phases.masks = roof_masks
    states = phases.search({early.motion: "E310 early-main-roof.fm2"}, exclusions, exact)
    registered.pop("earlier_movie_hashes")
    return dict(E310_support=checked, controls=controls, archived_origins=registered, exact_fall_targets=falls,
                available_duplicate_states={date: len(states) for date, states in sorted(exclusions.items())},
                comparison=states)


def report():
    path = OUT / "screen.json"
    full = json.loads(path.read_text())
    assert full["controls"] == prelock.controls()[-1]
    assert full["E310_support"] == json.loads(json.dumps(support()[-1]))
    comparison = full.pop("comparison")
    return dict(screen_sha256=roof.digest(path), **full,
                comparison={key: value for key, value in comparison.items() if key not in ("layers", "paths")},
                completed_updates=len(comparison["layers"]),
                last_complete_frame=comparison["layers"][-1]["date"] if comparison["layers"] else FIRST)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("screen", "report"))
    stage = parser.parse_args().stage
    print(json.dumps(screen() if stage == "screen" else report(), indent=2))


if __name__ == "__main__":
    main()
