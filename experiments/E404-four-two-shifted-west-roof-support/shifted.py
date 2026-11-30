#!/usr/bin/env python3
"""Verify one-tick position shifts at the stock 4-2 roof support."""

import argparse
import importlib.util
import json
from pathlib import Path
from time import monotonic


HERE = Path(__file__).resolve().parent
EXPERIMENTS = HERE.parent
ROOT = EXPERIMENTS.parent
OUT = ROOT / "local/experiments/E404"
LEFT = EXPERIMENTS / "E402-four-two-left-facing-zero-roof/candidates/left-facing-zero-roof.fm2"
LEFT_SHA = "d4b6d83f3776cce41d3b4761824cba55bc84e4a0b4ae4a6c7c296bbee4479766"
BRANCH, TURN, LAND = 7356, 7535, 7546
BRAKES = {"east": 7357, "west": 7537}
INPUTS = {"east": {7357: 66}, "west": {7535: 66, 7537: 194}}
RESIDUES = tuple(range(0, 256, 4))
CAP_MOVES, CAP_WIDTH, CAP_SECONDS = 45_000_000, 225_000, 120


def module(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    result = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(result)
    return result


phase = module("shifted_phase", EXPERIMENTS / "E401-four-two-early-roof-force-phases/phases.py")
floor = module("shifted_floor", EXPERIMENTS / "E400-four-two-west-pipe-lip-jump/floor.py")
archive, stairs = phase.archive, floor.stairs
floor.OUT = stairs.OUT = OUT


def camera(ram):
    return ram[0x71A] * 256 + ram[0x71C]


def controller_edits(original, movie):
    changes = {}
    for f, (old, new) in enumerate(zip(phase.inputs(original), phase.inputs(movie), strict=True), 1):
        if old != new:
            before, after = old.split("|"), new.split("|")
            assert before[:2] == after[:2] and before[3:] == after[3:], f
            changes[f] = phase.raw_pad(new)
    return changes


def reference():
    right, _, _, _, witness = phase.pinned_arrival()
    assert archive.digest(LEFT) == LEFT_SHA
    prior, prior_sha = stairs.pinned(ROOT / "local/experiments/E402/fceux-left-b-001", LEFT, TURN - 1, LAND)
    assert prior[TURN - 1] == right[TURN - 1]
    west = right | prior
    east = floor.describe(BRANCH, right[BRANCH])
    left = floor.describe(7536, west[7536])
    assert (east["x"], east["raw"], east["force"], east["facing"], east["state"]) == (282.0625, 40, 84, 1, 1)
    assert (left["x"], left["raw"], left["force"], left["facing"], left["state"]) == (732.0625, 40, 212, 2, 1)
    assert controller_edits(phase.MOVIE, LEFT) == {TURN: 66}
    return {"east": right, "west": west}, dict(E400=witness, E402_movie_sha256=LEFT_SHA, E402_trace_sha256=prior_sha)


def validate_shift(label, samples, original):
    brake = BRAKES[label]
    checks = 0
    for f in range(BRANCH, LAND + 1):
        before, after = original[f], samples[f]
        xp, motion, *vert = archive.turn.corner.pose(before)
        nx, physical, *result = archive.turn.corner.pose(after)
        if (nx != xp - int(f >= brake) or nx // 16 != xp // 16 or camera(after) != camera(before)
                or vert != result or before[0x70A] != after[0x70A] or before[0x785] != after[0x785]
                or physical[3:] != motion[3:]):
            return False, checks, f
        checks += 1
    states = tuple((samples[f][0x57], samples[f][0x705]) for f in (brake, brake + 1, LAND))
    expected = ((39, 112), (40, 84), (40, 196)) if label == "east" else ((39, 12), (40, 212), (40, 20))
    return states == expected, checks, None if states == expected else LAND


def observe():
    controls, receipt = reference()
    terrain = stairs.setup_terrain()
    recorded = stairs.movie_pads(phase.MOVIE)
    trials = [stairs.edited_trial(label, pads, recorded) for label, pads in INPUTS.items()]
    native = stairs.run_native("brakes", phase.MOVIE, BRANCH, LAND, trials, 12_000)
    cases, pinned_paths = {}, {}
    for label, edits in INPUTS.items():
        movie = floor.movie_for("brakes", label)
        assert controller_edits(phase.MOVIE, movie) == edits
        checked, sha = floor.pin(movie, f"fceux-{label}-001", BRANCH, LAND)
        assert checked == native[label]
        assert all(checked[f][0x6FC] == raw for f, raw in edits.items())
        eligible, points, problem = validate_shift(label, checked, controls[label])
        floor.compare_control(checked)
        if eligible:
            support = checked[LAND]
            pose, _, *vertical = archive.turn.corner.pose(support)
            assert pose == 757 * 16 and vertical == [0, 32, 0, 0, 56, 255]
            assert support[0x70A] == 144 and archive.jump.envelope.falls.signature(56) == archive.jump.envelope.falls.signature(0)
            assert camera(support) == 645
        landmarks = sorted({7356, BRAKES[label], BRAKES[label] + 1, 7534, 7535, 7536, LAND})
        cases[label] = dict(movie=str(movie.relative_to(ROOT)), movie_sha256=archive.digest(movie), trace_sha256=sha,
                            edits=edits, samples=len(checked), integer_path_samples=points, eligible=eligible,
                            first_disagreement=problem, frames={f: dict(floor.describe(f, checked[f]),
                                                                       camera=camera(checked[f])) for f in landmarks})
        pinned_paths[label] = controls[label] | checked
    stats = floor.load(OUT / "brakes-001/run.json")["counters"]
    return dict(pinned_originals=receipt, terrain_sha256=terrain, native=stats, cases=cases), pinned_paths


def rotate(paths, choices, delta):
    for f in reversed(choices):
        for force, path in tuple(paths.items()):
            after = (force + delta) % 256
            candidate = (f,) + path
            if after not in paths or len(candidate) < len(paths[after]):
                paths[after] = candidate
    return paths


def preparations(label, samples, cap_coasts):
    baseline = {f: archive.turn.corner.pose(ram)[:2] for f, ram in samples.items()}
    final_force = baseline[LAND][1][1]
    if label == "east":
        first = tuple(f for f in cap_coasts if f > BRAKES[label] + 1)
        late = ()
        turn_compatible = ()
        paths = rotate({final_force: ()}, first, -228)
    else:
        first = tuple(f for f in cap_coasts if f < TURN)
        late = tuple(range(BRAKES[label] + 2, LAND + 1))
        force_before_turn = baseline[TURN - 1][1][1]
        assert force_before_turn == 220
        at_turn = rotate({force_before_turn: ()}, first, -228)
        assert set(at_turn) == set(RESIDUES)
        # The grounded Left+B needs force >= 208, and the inherited
        # Right on the jump leaves 200..244 before doubled friction.
        # Keep the latter and the Right recovery fixed to lose exactly one tick.
        turn_compatible = sorted(force for force in at_turn if force >= 208)
        paths = {(final_force + force - force_before_turn) % 256: at_turn[force]
                 for force in turn_compatible}
        for f in late:
            before, after = samples[f - 1], samples[f]
            motion, target = baseline[f - 1][1], baseline[f][1]
            assert (before[0x1D] in (1, 2) and motion[2:5] == (40, 2, 1)
                    and before[0x490] == after[0x490] == 255 and after[0x6FC] in (65, 193))
            coast = phase.move(motion, before, after, after[0x6FC] ^ 1)
            assert coast == (target[0], (target[1] - 456) % 256, *target[2:])
        paths = rotate(paths, late, -456)
    assert all(samples[f][0x6FC] in (65, 193) for f in first)

    preparations = {force: tuple(sorted(path)) for force, path in paths.items()}
    checks = 0
    for force, path in preparations.items():
        x, motion = baseline[phase.FIRST]
        toggled = set(path)
        for f in range(phase.FIRST + 1, LAND + 1):
            before, after = samples[f - 1], samples[f]
            pad = after[0x6FC] ^ int(f in toggled)
            motion = phase.move(motion, before, after, pad)
            x += motion[0]
            wanted_x, wanted = baseline[f]
            assert (x, motion[0], motion[2:]) == (wanted_x, wanted[0], wanted[2:]), (label, f, force)
            checks += 1
        assert motion[1] == force
    return preparations, dict(anchor=phase.FIRST, first_coasts=len(first), late_coasts=late,
                              turn_compatible=turn_compatible, checked_updates=checks + len(late),
                              supported=len(preparations), minimum_toggles={str(f): len(p) for f, p in preparations.items()},
                              grants=sorted(set(RESIDUES).difference(preparations)))


def compare(observation, pinned):
    old = EXPERIMENTS / "E401-four-two-early-roof-force-phases/evidence.json"
    ranges = json.loads(old.read_text())["preparation"]["eligible_toggle_ranges"]
    assert all(interval["delta"] == -228 for interval in ranges)
    coasts = tuple(f for interval in ranges for f in range(interval["first"], interval["last"] + 1))
    assert len(coasts) == 150 and len(set(coasts)) == len(coasts)
    preparations_by_arm = {label: preparations(label, pinned[label], coasts)
                           for label, case in observation["cases"].items() if case["eligible"]}
    assert sum(stats["checked_updates"] for _, stats in preparations_by_arm.values()) <= 40_000

    _, tiles, controls = archive.first.prelock.controls()
    goals, proof = archive.zero.backwards(tiles)
    assert list(goals) == [7630] and len(goals[7630]) == 56
    arms = {}
    deadline = monotonic() + CAP_SECONDS
    remaining = CAP_MOVES
    for label, (paths, stats) in preparations_by_arm.items():
        case = observation["cases"][label]
        x, motion = archive.turn.corner.pose(pinned[label][LAND])[:2]
        assert x == 757 * 16
        roots = {(x, (motion[0], force, *motion[2:])):
                 dict(movie=case["movie"], movie_sha256=case["movie_sha256"], force=force,
                      toggle_frames=paths.get(force), button_supported=force in paths)
                 for force in RESIDUES}
        time_left = deadline - monotonic()
        if remaining <= 0 or time_left <= 0:
            forward = {"interrupted": {"date": LAND, "limit": "movement" if remaining <= 0 else "time"}}
        else:
            archive.MAX_MOVES, archive.MAX_WIDTH, archive.MAX_SECONDS = remaining, CAP_WIDTH, time_left
            forward = archive.search(0, goals, {(0, LAND): roots}, x)
            remaining -= forward["counts"]["advances"]
            forward.pop("earliest_archived_supports")
        arms[label] = dict(preparation=stats, paths=paths, forward=forward)
    return dict(observation=observation, controls=controls, fall_gates=proof, arms=arms)


def compact(result):
    arms = {label: {k: value for k, value in arm.items() if k != "paths"}
            for label, arm in result["arms"].items()}
    return result | dict(arms=arms)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("observe", "compare"))
    args = parser.parse_args()
    observation, pinned = observe()
    if args.stage == "compare":
        full = compare(observation, pinned)
        floor.report(OUT / "compare.json", full)
        result = compact(full)
    else:
        result = observation
    floor.report(OUT / f"{args.stage}-compact.json", result)
    print(json.dumps(result, indent=2, sort_keys=True))
