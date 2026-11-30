#!/usr/bin/env python3
"""Verify and compare the stock left-facing 4-2 roof arrival."""

import argparse
import importlib.util
import json
from pathlib import Path
import sys


ROOT = Path(__file__).resolve().parents[2]
EXPERIMENTS = ROOT / "experiments"
OUT = ROOT / "local/experiments/E402"
TURN, TAKEOFF, LAND = 7535, 7536, 7546
LEFT_B = 66


def module(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    result = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(result)
    return result


phase = module("left_early_phase", EXPERIMENTS / "E401-four-two-early-roof-force-phases/phases.py")
floor = module("left_floor_controls", EXPERIMENTS / "E400-four-two-west-pipe-lip-jump/floor.py")
stairs, archive = floor.stairs, phase.archive
stairs.OUT = floor.OUT = OUT


def observe():
    samples, pads, _, _, proof = phase.pinned_arrival()
    terrain = stairs.setup_terrain()
    floor.compare_control({f: samples[f] for f in range(TURN - 1, LAND + 1)})
    before = stairs.pose(samples[TURN - 1])
    assert (before.x / 16, before.y, before.state, before.motion[:5]) == (727.0625, 64, 0, (40, 220, 40, 1, 1))
    assert pads[TURN] == 65 and pads[TAKEOFF] == 193 and not before.previous_a
    original = stairs.movie_pads(phase.MOVIE)
    trial = stairs.edited_trial("left-b", {TURN: LEFT_B}, original)
    changed = stairs.run_native("left-b", phase.MOVIE, TURN - 1, LAND, [trial], 10_000)["left-b"]
    assert changed[TURN - 1] == samples[TURN - 1]
    floor.compare_control(changed)
    movie = floor.movie_for("left-b", "left-b")
    pinned, trace_sha = floor.pin(movie, "fceux-left-b-001", TURN - 1, LAND)
    assert pinned == changed
    assert pinned[TURN][0x6FC] == LEFT_B
    assert all(pinned[f][0x6FC] == samples[f][0x6FC] for f in pinned if f != TURN)
    frames = {f: floor.describe(f, pinned[f]) for f in (TURN - 1, TURN, TAKEOFF, LAND)}
    arrival = frames[LAND] | {"camera": pinned[LAND][0x71A] * 256 + pinned[LAND][0x71C]}
    zero = archive.jump.envelope.falls.signature
    eligible = (arrival["x"], arrival["y"], arrival["state"], arrival["raw"], arrival["cache"],
                arrival["facing"], arrival["moving"], arrival["y_fraction"], arrival["fall"], arrival["sides"]) == (
                    757.0625, 32, 0, 40, 40, 2, 1, 56, 144, 255)
    eligible = eligible and zero(arrival["y_fraction"]) == zero(0)
    result = dict(pinned_E400=proof, terrain_sha256=terrain, changed_movie=str(movie.relative_to(ROOT)),
                  changed_movie_sha256=floor.digest(movie), changed_trace_sha256=trace_sha,
                  native=floor.load(OUT / "left-b-001/run.json")["counters"],
                  matched_samples=len(pinned), eligible=eligible, arrival=arrival, frames=frames)
    floor.report(OUT / "observation.json", result)
    return result, samples, pads, pinned


def rotations(entries, deltas):
    for date, adjustment in reversed(tuple(deltas.items())):
        for force, previous in tuple(entries.items()):
            target = (force + adjustment) % 256
            path = tuple(sorted((*previous, date)))
            if target not in entries or len(path) < len(entries[target]):
                entries[target] = path
    return entries


def before_turn(samples, pads):
    anchor = phase.FIRST
    original = {f: archive.turn.corner.pose(row)[:2] for f, row in samples.items()}
    choices = {}
    for date in range(anchor + 1, TURN):
        before, after = samples[date - 1], samples[date]
        x, motion = original[date - 1]
        target_x, target = original[date]
        assert target_x - x == 40 and phase.move(motion, before, after, pads[date]) == target
        assert all((row[0x0E], row[0x490] & 1, row[0x704], row[0x747], row[0x785], row[0x3A1])
                   == (8, 1, 0, 0, 0, 0) for row in (before, after))
        if (before[0x1D] in (1, 2) and motion[2:5] == (40, 1, 1)
                and before[0x490] == after[0x490] == 255 and pads[date] in (64, 65, 192, 193)):
            coast = phase.move(motion, before, after, pads[date] ^ 1)
            delta = -228 if pads[date] & 1 else 228
            assert coast == (target[0], (target[1] + delta) % 256, *target[2:])
            choices[date] = delta
    return original, choices


def after_turn(pinned):
    choices = {}
    for date in range(TAKEOFF, LAND + 1):
        before, after = pinned[date - 1], pinned[date]
        motion = archive.turn.corner.pose(before)[1]
        expected = archive.turn.corner.pose(after)[1]
        assert before[0x490] == after[0x490] == 255 and motion[2:5] == (40, 2, 1)
        assert after[0x6FC] in (64, 65, 192, 193)
        assert phase.move(motion, before, after, after[0x6FC]) == expected
        coast = phase.move(motion, before, after, after[0x6FC] ^ 1)
        delta = -456 if after[0x6FC] & 1 else 456
        assert coast == (expected[0], (expected[1] + delta) % 256, *expected[2:])
        choices[date] = delta
    return choices


def preparations(samples, pads, pinned):
    original, pre = before_turn(samples, pads)
    post = after_turn(pinned)
    old_before = original[TURN - 1][1]
    prior = rotations({old_before[1]: ()}, pre)
    assert old_before[1] == 220
    left_before = archive.turn.corner.pose(pinned[TURN])[1]
    final_base = archive.turn.corner.pose(pinned[LAND])[1]
    left = {}
    checks = 0
    for force, path in prior.items():
        adjusted = (old_before[0], force, *old_before[2:])
        adjusted = phase.move(adjusted, samples[TURN - 1], pinned[TURN], LEFT_B)
        checks += 1
        if (adjusted[0], adjusted[2:]) == (left_before[0], left_before[2:]):
            left[force] = path
    assert set(left) == {force for force in prior if force >= 208}
    base_paths = {(final_base[1] + force - old_before[1]) % 256: path for force, path in left.items()}
    paths = rotations(base_paths, post)
    combined = samples | pinned
    for force, path in paths.items():
        x, motion = original[phase.FIRST]
        toggled = set(path)
        for date in range(phase.FIRST + 1, LAND + 1):
            before, after = combined[date - 1], combined[date]
            raw = after[0x6FC] ^ int(date in toggled)
            motion = phase.move(motion, before, after, raw)
            x += motion[0]
            wanted_x, wanted = archive.turn.corner.pose(after)[:2]
            assert (x, motion[0], motion[2:]) == (wanted_x, wanted[0], wanted[2:]), (date, force)
            checks += 1
        assert motion[1] == force
    assert len(paths) <= 64 and checks <= 30_000
    return paths, dict(anchor=phase.FIRST, initial_toggles=len(pre), initial_residues=len(prior),
                       turn_compatible=sorted(left), left_air_toggles=sorted(post),
                       final_residues=len(paths), updates=checks,
                       maximum_toggles=max(map(len, paths.values()), default=0))


def compare():
    observation, samples, pads, pinned = observe()
    if not observation["eligible"]:
        return dict(observation=observation, continuation=None)
    paths, prepared = preparations(samples, pads, pinned)
    x, measured = archive.turn.corner.pose(pinned[LAND])[:2]
    _, tiles, controls = archive.first.prelock.controls()
    goals, proof = archive.zero.backwards(tiles)
    assert list(goals) == [7630] and len(goals[7630]) == 56
    roots = {}
    for force in range(0, 256, 4):
        motion = (measured[0], force, *measured[2:])
        roots[x, motion] = dict(movie=observation["changed_movie"],
                                movie_sha256=observation["changed_movie_sha256"],
                                force=force, toggles=paths.get(force), button_supported=force in paths)
    archive.MAX_MOVES, archive.MAX_WIDTH, archive.MAX_SECONDS = 65_000_000, 500_000, 120
    forward = archive.search(0, goals, {(0, LAND): roots}, x)
    forward.pop("earliest_archived_supports")
    result = dict(observation=observation, preparation=prepared, paths=paths, controls=controls,
                  fall_gates=proof, continuation=forward)
    floor.report(OUT / "screen.json", result)
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("observe", "compare"))
    args = parser.parse_args()
    result = observe()[0] if args.stage == "observe" else compare()
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
