#!/usr/bin/env python3
"""Check negative-motion launches from the archived west Y80 footholds."""

import argparse
from collections import Counter, defaultdict
import json
from pathlib import Path
import sys


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / "experiments/E388-four-two-tall-pipe-west-lip-rehop"))
import rehop


carry, shelf, model, release, plant = rehop.carry, rehop.shelf, rehop.model, rehop.release, rehop.plant
OUT = ROOT / "local/experiments/E327"
PARENT = rehop.PARENT
FIRST, LAST_LAUNCH, PACE = 7100, 7107, rehop.PACE
MAX_ADVANCES, WIDTH = 8_000_000, 450_000
REPRESENTATIVE = "coast-6-turn-7096"
SHARED = "13020cd532b8089030629b13713d13031fabc96ccca6960d7e7325d7b1dc535f"


def archived(batch, identities):
    folder = OUT / batch
    data = carry.load(folder / "run.json")
    trace = carry.digest(folder / "trace.csv")
    assert data["status"] == "complete" and data["outputs_sha256"]["trace.csv"] == trace
    assert data["hashes_sha256"]["movie"] == carry.digest(PARENT) and data["counters"]["control_replays"] == 1
    assert data["hashes_sha256"]["rom"] == carry.load(ROOT / "toolchain.json")["baseline"]["rom_file_sha256"]
    paths = {name: folder / "candidates" / f"{name}.fm2" for name in identities}
    assert all(carry.digest(movie) == data["candidate_sha256"][movie.name] for movie in paths.values())
    rows = defaultdict(dict)
    for name, frame, ram in carry.observed(folder):
        if name in paths:
            rows[name][frame] = ram
    assert set(rows) == set(paths)
    return rows, paths, trace


def prepare():
    _, _, tiles, heights, plant_proof = plant.controls()
    east = release.PREVIOUS / "candidates/under-plant.fm2"
    east_ram, _ = carry.pin_samples(east, OUT / "fceux-under-plant-001")
    labels = [f"coast-{i}-turn-7096" for i in range(8)]
    west, movies, trace = archived("body-001", labels)
    assert carry.digest(movies[REPRESENTATIVE]) == SHARED
    roots = {}
    for name, history in west.items():
        current = history[FIRST]
        assert rehop.plant_record(current) == rehop.plant_record(east_ram[FIRST])
        assert release.terrain(current) == release.terrain(east_ram[FIRST]) and carry.live(current)
        base = shelf.observed(current)
        assert (base.x, base.y, base.state, base.camera, base.sides, base.timer) in (
            (19893, 80, 0, 1130, 2, 16), (19894, 80, 0, 1130, 2, 16),
        )
        assert base.motion[0] == 0 and base.motion[2] in (1, 2) and base.motion[3:5] == (2, 2)
        assert (current[0x754], current[0x3D9]) == (1, 0)
        roots.setdefault(base, movies[name])
    state = shelf.observed(west[REPRESENTATIVE][FIRST])
    assert state.motion[1:3] == (20, 1) and len(roots) == 8
    assert tuple(tiles[(x, 96)] for x in (1232, 1248, 1264)) == (0, 0x12, 0x13)
    assert (max(root.x for root in roots)
            + model.maximum_motion(0, PACE - LAST_LAUNCH)) == 21370 < release.TARGET

    previous_names = [f"root-3-west-{delay}-{hold}" for delay in (0, 1) for hold in (7, 9)]
    old, old_movies, old_trace = archived("release-001", previous_names)
    neutral = []
    for name, history in old.items():
        assert history[FIRST] == west[REPRESENTATIVE][FIRST]
        last_safe = fatal = None
        controls = 0
        for frame in range(FIRST + 1, max(history) + 1):
            previous, current = history[frame - 1], history[frame]
            assert previous[0xD0] == heights[frame]
            assert rehop.plant_record(previous) == rehop.plant_record(east_ram[frame - 1])
            before = shelf.observed(previous)
            guess = model.move(tiles, before, current[0x6FC])
            controls += 1
            occurred = plant.check_boxes(before, current, guess, frame, heights[frame])
            assert occurred is (current[0x0E] == 11)
            if occurred:
                fatal = carry.pose(frame, current)
                break
            last_safe = carry.pose(frame, current)
        assert fatal is not None and last_safe is not None
        neutral.append(dict(name=name, movie_sha256=carry.digest(old_movies[name]), checked_updates=controls,
                            last_safe=last_safe, fatal=fatal))
    assert [item["fatal"]["frame"] for item in neutral] == [7125, 7127, 7125, 7129]
    proof = dict(body_trace_sha256=trace, neutral_trace_sha256=old_trace, neutral=neutral, live_plant=plant_proof,
                 roots=[dict(rehop.describe(FIRST, root), id=path.stem, movie_sha256=carry.digest(path))
                        for root, path in roots.items()], late_launch_pace_bound=21370 / 16)
    return roots, state, tiles, heights, proof


def explicit(state, tiles, heights, bound):
    diagnostics, counts, first_clear = [], Counter(), None
    for frame in range(FIRST + 1, PACE + 1):
        pad = 194 if frame == 7101 else 192 if frame <= 7103 else 193 if frame <= 7109 else 65
        counts["advances"] += 1
        incoming_x, incoming_y = plant.incoming_player(state, pad)
        state = rehop.next_state(state, pad, frame, tiles, heights, counts)
        if state is None:
            diagnostics.append(dict(frame=frame, incoming_x=incoming_x, incoming_y=incoming_y, pad=pad,
                                    result="modeled path stops"))
            break
        projected = (state.x + model.maximum_motion(state.motion[0], PACE - frame)) / 16
        row = dict(rehop.describe(frame, state), pad=pad, incoming_x=incoming_x, incoming_y=incoming_y,
                   projected_x=projected, eligible=rehop.permits(bound, state, frame))
        if first_clear is None and incoming_x >= 1267 and state.x // 16 >= 1267:
            first_clear = row
        if frame <= 7104 or frame >= 7124:
            diagnostics.append(row)
    return dict(samples=diagnostics, first_clear=first_clear, counts=dict(counts))


def joint_pass(state, cleared):
    return cleared and state.motion[0] == 40 and state.x >= release.TARGET and state.x // 16 - state.camera >= rehop.MIN_GAP


def search(roots, tiles, heights, bound, allowance):
    initial, rejected = {}, []
    greatest_root_x = max(state.x for state in roots)
    for state, movie in roots.items():
        if rehop.permits(bound, state, FIRST):
            initial[state, False] = (movie, b"")
        else:
            rejected.append(movie.stem)
    cohorts = {None: initial}
    counts, layers, limits, passes, exhausted = Counter(), [], [], [], {}
    for frame in range(FIRST + 1, PACE + 1):
        following = defaultdict(dict)
        halted = set()
        for launch, active in cohorts.items():
            for (old, cleared), (movie, path) in active.items():
                for pad in model.options(old.state == 0):
                    next_launch = frame if launch is None and pad & 128 and not old.previous_a else launch
                    if next_launch in halted:
                        continue
                    if counts["advances"] >= allowance:
                        limits.append(dict(frame=frame, launch=launch, reason="advance limit"))
                        return dict(layers=layers, counts=dict(counts), initial_joint_rejections=rejected,
                                    limits=limits, passes=passes, exhausted=exhausted)
                    counts["advances"] += 1
                    state = rehop.next_state(old, pad, frame, tiles, heights, counts)
                    if state is None:
                        continue
                    if next_launch is None:
                        if state.state != 0 or state.y != 80 or frame >= LAST_LAUNCH:
                            counts["left west support before A"] += 1
                            continue
                        assert state.motion[0] <= 0 and state.x <= greatest_root_x
                    if not rehop.permits(bound, state, frame):
                        counts["joint rejection"] += 1
                        continue
                    new_clear = cleared or state.x // 16 >= 1267
                    next_path = path + bytes((pad,))
                    if frame == PACE:
                        if joint_pass(state, new_clear):
                            passes.append(dict(rehop.describe(frame, state), origin=str(movie.relative_to(ROOT)),
                                               launch=next_launch, pads=list(next_path)))
                        continue
                    following[next_launch].setdefault((state, new_clear), (movie, next_path))
                    if len(following[next_launch]) > WIDTH:
                        limits.append(dict(frame=frame, launch=next_launch, reason="layer limit"))
                        del following[next_launch]
                        halted.add(next_launch)
                if launch in halted:
                    break
        for launch in cohorts:
            if launch not in following and launch not in halted:
                exhausted[str(launch)] = frame
        layers.append(dict(frame=frame, states_by_launch={str(launch): len(states) for launch, states in following.items()},
                           advances=counts["advances"]))
        if not following:
            break
        cohorts = following
    return dict(layers=layers, counts=dict(counts), initial_joint_rejections=rejected,
                limits=limits, passes=passes, exhausted=exhausted)


def main():
    args = argparse.ArgumentParser(description=__doc__)
    args.add_argument("stage", choices=("controls", "search"))
    options = args.parse_args()
    roots, state, tiles, heights, proof = prepare()
    report = dict(controls=proof)
    if options.stage == "search":
        bound = rehop.refine.Projection()
        shelf.TARGET = release.TARGET
        witness = explicit(state, tiles, heights, bound)
        compared = search(roots, tiles, heights, bound, MAX_ADVANCES - witness["counts"]["advances"])
        report.update(witness=witness, comparison=compared, projection=rehop.projection_stats(bound))
    print(json.dumps(report, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
