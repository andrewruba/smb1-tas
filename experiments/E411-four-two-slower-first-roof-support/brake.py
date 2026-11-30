#!/usr/bin/env python3
"""Verify three last-air brakes at the stock 4-2 roof landing."""

import argparse
import importlib.util
import json
from pathlib import Path


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
OUT = ROOT / "local/experiments/E411"
E404 = HERE.parent / "E404-four-two-shifted-west-roof-support"
spec = importlib.util.spec_from_file_location("roof_shift", E404 / "shifted.py")
shifted = importlib.util.module_from_spec(spec)
spec.loader.exec_module(shifted)
phase, archive, floor, stairs = shifted.phase, shifted.archive, shifted.floor, shifted.stairs
floor.OUT = stairs.OUT = OUT

BRANCH, AIR, LAND = 7534, 7545, 7546
LEFT_B, B = 66, 64
RELEASE = 7630
RESIDUES = tuple(range(0, 256, 4))
RECIPES = {
    "east-39": {LAND: LEFT_B},
    "west-39": {shifted.TURN: LEFT_B, LAND: LEFT_B},
    "west-38": {shifted.TURN: LEFT_B, AIR: B, LAND: LEFT_B},
}
PRE_X = 754 * 16 + 9
EXPECTED = {label: (PRE_X + raw, (raw, force, raw, face, 1, True, 0))
            for label, raw, force, face in (("east-39", 39, 196, 1), ("west-39", 39, 20, 2), ("west-38", 38, 76, 2))}
GROUPS = {"east-39": range(28, 256, 4), "west-39": range(0, 56, 4), "west-38": range(56, 256, 4)}


def controls():
    rows, receipt = shifted.reference()
    terrain = stairs.setup_terrain()
    solid = stairs.wall.solid
    assert all((solid(x + 3, 64), solid(x + 12, 64), solid(x + 2, 56), solid(x + 13, 56))
               == (False, True, False, False) for x in (756, 757))
    assert solid(768, 64) and not solid(767, 64)
    for direction, face, force in (("east", 1, 168), ("west", 2, 220)):
        samples = rows[direction]
        assert archive.turn.corner.pose(samples[AIR]) == (PRE_X, (40, force, 40, face, 1, True, 0),
                                                         1, 32, 255, 208, 104, 255)
        assert archive.turn.corner.pose(samples[LAND])[2:] == (0, 32, 0, 0, 56, 255)
        assert all(archive.turn.corner.pose(samples[f])[0] == PRE_X - (AIR - f) * 40
                   for f in range(phase.FIRST, AIR + 1))
        assert samples[AIR][0x70A] == samples[LAND][0x70A] == 144 and samples[LAND][0x6FC] == 65
    return rows, dict(receipt, terrain_sha256=terrain)


def observe():
    parents, source = controls()
    original = stairs.movie_pads(phase.MOVIE)
    trials = [stairs.edited_trial(label, pads, original) for label, pads in RECIPES.items()]
    native = stairs.run_native("last-air", phase.MOVIE, BRANCH, LAND, trials, 10_000)
    cases, verified = {}, {}
    for label, recipe in RECIPES.items():
        direction = label.split("-")[0]
        movie = floor.movie_for("last-air", label)
        assert shifted.controller_edits(phase.MOVIE, movie) == recipe
        rows, sha = floor.pin(movie, f"fceux-{label}-001", BRANCH, LAND)
        assert rows == native[label] and rows[BRANCH] == parents[direction][BRANCH]
        assert all(rows[f][0x6FC] == raw for f, raw in recipe.items())
        floor.compare_control(rows)
        root = archive.turn.corner.pose(rows[LAND])
        signature = archive.jump.envelope.falls.signature
        eligible = (root[:2] == EXPECTED[label] and root[2:] == (0, 32, 0, 0, 56, 255)
                    and rows[LAND][0x70A] == 144 and signature(root[6]) == signature(0))
        prefix = archive.turn.corner.pose(rows[AIR])
        # The two-row arm changes only retained force before landing.
        before = archive.turn.corner.pose(parents[direction][AIR])
        force = 20 if label == "west-38" else before[1][1]
        assert prefix == (before[0], (before[1][0], force, *before[1][2:]), *before[2:])
        frame_data = {f: dict(floor.describe(f, rows[f]), camera=shifted.camera(rows[f])) for f in (AIR, LAND)}
        cases[label] = dict(eligible=eligible, changes=recipe, frames=frame_data, samples=len(rows),
                            movie=str(movie.relative_to(ROOT)), movie_sha256=archive.digest(movie), trace_sha256=sha)
        if eligible:
            verified[label] = rows
    counters = floor.load(OUT / "last-air-001/run.json")["counters"]
    assert counters["emulated_frames"] <= 10_000 and len(cases) * LAND <= 23_000
    return dict(parents=source, native=counters, cases=cases), parents, verified


def coast_paths(parents):
    receipt = floor.load(phase.HERE / "evidence.json")
    windows = receipt["preparation"]["eligible_toggle_ranges"]
    assert all(window["delta"] == -228 for window in windows)
    east = tuple(f for window in windows for f in range(window["first"], window["last"] + 1) if f <= AIR)
    assert len(east) == 149 and min(east) == shifted.BRANCH + 1
    east_paths = shifted.rotate({168: ()}, east, -228)

    before_turn = tuple(f for f in east if f < shifted.TURN)
    pre_turn_paths = shifted.rotate({220: ()}, before_turn, -228)
    assert len(before_turn) == 140 and set(pre_turn_paths) == set(RESIDUES)
    same_pace = {f: edits for f, edits in pre_turn_paths.items() if f >= 208}
    assert len(same_pace) == 12
    # Both the reference pre-turn force and its final air force are 220.
    west = parents["west"]
    assert stairs.pose(west[shifted.TURN - 1]).motion[1] == stairs.pose(west[AIR]).motion[1] == 220
    late = tuple(range(shifted.TURN + 1, AIR + 1))
    for f in late:
        previous, after = west[f - 1], west[f]
        wanted = stairs.pose(after).motion
        pad = after[0x6FC]
        assert pad in (65, 193) and wanted[2:5] == (40, 2, 1)
        assert phase.move(stairs.pose(previous).motion, previous, after, pad ^ 1) == (
            wanted[0], (wanted[1] - 456) % 256, *wanted[2:])
    west_paths = shifted.rotate(same_pace, late, -456)
    assert set(east_paths) == set(west_paths) == set(RESIDUES)
    counts = dict(east_coasts=len(east), west_pre_turn_coasts=len(before_turn), west_air_coasts=len(late),
                  late_checks=len(late), represented_air_phases={"east": len(east_paths), "west": len(west_paths)})
    return {"east": east_paths, "west": west_paths}, counts


def roots_for(parents, pinned):
    paths, stats = coast_paths(parents)
    checks = stats["late_checks"]
    roots, phases = {}, {label: {} for label in pinned}
    for direction, force_paths in paths.items():
        if not any(label.startswith(direction) for label in pinned):
            continue
        rows = parents[direction]
        base = {f: stairs.pose(rows[f]) for f in range(shifted.BRANCH, LAND + 1)}
        source = phase.MOVIE if direction == "east" else shifted.LEFT
        source_path, source_sha = str(source.relative_to(ROOT)), archive.digest(source)
        for force, toggles in force_paths.items():
            state = base[shifted.BRANCH]
            toggled = set(toggles)
            for f in range(shifted.BRANCH + 1, AIR + 1):
                state = stairs.wall.step(state, rows[f][0x6FC] ^ int(f in toggled))
                wanted = base[f]
                assert state == wanted._replace(motion=(wanted.motion[0], state.motion[1], *wanted.motion[2:])), (
                    direction, f, force, state, wanted)
                checks += 1
            assert state.x == PRE_X and state.motion[0] == state.motion[2] == 40 and state.motion[1] == force
            state = stairs.wall.step(state, LEFT_B)
            raw, final_force, *_ = state.motion
            checks += 1
            if raw == 40:
                assert direction == "east" and force >= 228
                continue
            label = f"{direction}-{raw}"
            assert final_force in GROUPS[label]
            if label not in pinned:
                continue
            target = stairs.pose(pinned[label][LAND])
            assert state == target._replace(motion=(raw, final_force, *target.motion[2:])), (state, target)
            pads = {f: rows[f][0x6FC] ^ 1 for f in sorted(toggled)} | {LAND: LEFT_B}
            roots[state.x, state.motion] = dict(arm=label, movie=source_path, movie_sha256=source_sha,
                                                phase_before_brake=force, input_changes=pads)
            phases[label][final_force] = len(pads) - 1
    assert checks <= 38_000
    grants = {label: sorted(set(GROUPS[label]).difference(phases[label])) for label in pinned}
    assert not any(grants.values())
    return roots, dict(stats, checks=checks, supported={label: len(found) for label, found in phases.items()},
                       minimum_optional_coasts=phases, unsupported=grants)


def first_ground():
    x, measured = EXPECTED["east-39"]
    neutral = phase.roof.advance(measured, phase.roof.input_class(B, True, True))
    next_x = x + neutral[0]
    assert next_x == 759 * 16 + 6 and neutral == (38, 244, 38, 1, 1, True, 0)
    comparisons = 0
    for face in (1, 2):
        for force in RESIDUES:
            cap = (40, force, 40, face, 1, True, 0)
            for motion, _ in archive.turn.ground_moves(cap):
                comparisons += 1
                could_join = archive.first.WEST_SUPPORT <= next_x - motion[0] <= PRE_X + 40 and motion == neutral
                assert not could_join
    return dict(frame=LAND + 1, x=next_x / 16, motion=neutral, input=B, e407_movement_classes=comparisons)


def compare(observation, parents, verified):
    if not verified:
        return dict(observation=observation, continuation=None)
    roots, preparation = roots_for(parents, verified)
    assert roots
    new_successor = first_ground() if "east-39" in verified else None
    _, tiles, controls = archive.first.prelock.controls()
    goals, fall_gates = archive.zero.backwards(tiles)
    assert list(goals) == [RELEASE] and len(goals[RELEASE]) == 56
    archive.MAX_MOVES, archive.MAX_WIDTH, archive.MAX_SECONDS = 18_000_000, 225_000, 120
    forward = archive.search(0, goals, {(0, LAND): roots}, PRE_X + 40)
    forward.pop("earliest_archived_supports")
    if forward["counts"]["matches"]:
        print(f"Matched {forward['counts']['matches']} exact releases.", flush=True)
    return dict(observation=observation, preparation=preparation, first_ground=new_successor,
                fall_gates=fall_gates, controls=controls, continuation=forward)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("observe", "compare"))
    options = parser.parse_args()
    observation, parents, verified = observe()
    report = observation if options.stage == "observe" else compare(observation, parents, verified)
    encoded = json.dumps(report, indent=2, sort_keys=True) + "\n"
    (OUT / f"{options.stage}.json").write_text(encoded)
    print(encoded, end="")
