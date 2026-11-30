#!/usr/bin/env python3
"""Verify a fixed early left-facing roof hop and compare its release states."""

import argparse
import importlib.util
import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
EXPERIMENTS = ROOT / "experiments"
OUT = ROOT / "local/experiments/E405"
PREVIOUS = EXPERIMENTS / "E402-four-two-left-facing-zero-roof"
SOURCE = PREVIOUS / "candidates/left-facing-zero-roof.fm2"
SOURCE_TRACE = ROOT / "local/experiments/E402/fceux-left-b-001"
ROOT_FRAME, LAND, BRAKE = 7546, 7567, 7568

spec = importlib.util.spec_from_file_location("early_left_input", PREVIOUS / "left_roof.py")
left = importlib.util.module_from_spec(spec)
spec.loader.exec_module(left)
floor, stairs, archive = left.floor, left.stairs, left.archive
stairs.OUT = floor.OUT = OUT


def observe():
    evidence = floor.load(PREVIOUS / "evidence.json")
    previous = evidence["observation"]
    source, pin = stairs.pinned(SOURCE_TRACE, SOURCE, left.TURN - 1, ROOT_FRAME)
    assert previous["changed_trace_sha256"] == pin and previous["changed_movie_sha256"] == floor.digest(SOURCE)
    terrain = stairs.setup_terrain()
    assert terrain == previous["terrain_sha256"]
    p = stairs.pose(source[ROOT_FRAME])
    assert (p.x / 16, p.y, p.state, p.fraction, p.fall, p.sides) == (757.0625, 32, 0, 56, 144, 3)
    assert p.motion == (40, 164, 40, 2, 1, True, 0) and not p.previous_a
    assert all(not stairs.wall.solid(x, y) for x in range(752, 829, 16) for y in (32, 48))
    assert all(stairs.wall.solid(x, 64) for x in range(768, 817, 16))

    pads = {f: 65 for f in range(ROOT_FRAME + 1, BRAKE + 1)}
    pads[ROOT_FRAME + 1], pads[ROOT_FRAME + 2], pads[BRAKE] = 193, 64, 66
    trial = stairs.edited_trial("a1-coast", pads, stairs.movie_pads(SOURCE))
    native = stairs.run_native("reland", SOURCE, ROOT_FRAME, BRAKE, [trial], 10_000)["a1-coast"]
    assert native[ROOT_FRAME] == source[ROOT_FRAME]
    floor.compare_control(native)
    movie = floor.movie_for("reland", "a1-coast")
    pinned, trace_sha = floor.pin(movie, "fceux-reland-001", ROOT_FRAME, BRAKE)
    assert pinned == native
    result = {f: floor.describe(f, pinned[f]) for f in (ROOT_FRAME, ROOT_FRAME + 1, ROOT_FRAME + 2, LAND, BRAKE)}
    arrival, brake = result[LAND], result[BRAKE]
    first_land = next(f for f in range(ROOT_FRAME + 1, BRAKE + 1) if pinned[f][0x1D] == 0)
    zero = archive.jump.envelope.falls.signature
    eligible = (first_land == LAND and (arrival["x"], arrival["y"], arrival["raw"], arrival["cache"], arrival["force"],
                  arrival["facing"], arrival["moving"], arrival["y_fraction"], arrival["fall"], arrival["sides"]) == (
                      809.5625, 32, 40, 40, 68, 2, 1, 40, 144, 255)
                and (brake["x"], brake["raw"], brake["force"]) == (811.9375, 38, 164)
                and zero(arrival["y_fraction"]) == zero(0))
    observation = dict(source_sha256=floor.digest(SOURCE), source_trace_sha256=pin, terrain_sha256=terrain,
                       movie=str(movie.relative_to(ROOT)), movie_sha256=floor.digest(movie),
                       trace_sha256=trace_sha, matched_samples=len(pinned), poses=result,
                       native_counters=floor.load(OUT / "reland-001/run.json")["counters"], eligible=eligible)
    floor.report(OUT / "observation.json", observation)
    return observation, evidence, source, pinned, pads


def prepared(evidence, source, reland, pads):
    original, inherited, _, _, _ = left.phase.pinned_arrival()
    paths, audit = left.preparations(original, inherited, source)
    assert json.loads(json.dumps(paths)) == evidence["paths"]
    assert audit == evidence["preparation"] and len(paths) == 64
    root = stairs.pose(reland[ROOT_FRAME])
    actual = {f: stairs.pose(row) for f, row in reland.items()}
    states, receipts = {}, {}
    updates = audit["updates"]
    for force, prep in paths.items():
        p = root._replace(motion=(root.motion[0], force, *root.motion[2:]))
        for f in range(ROOT_FRAME + 1, LAND + 1):
            p = stairs.wall.step(p, pads[f])
            observed = actual[f]
            same_motion = (observed.motion[0], p.motion[1], *observed.motion[2:])
            assert p == observed._replace(motion=same_motion), (f, force, p)
            updates += 1
        final = p.motion[1]
        assert final == (force + 160) % 256
        receipts[final] = force
        states[p.x, p.motion] = dict(roof_force=force, toggles=prep)
    assert len(states) == 64 and updates <= 20_000
    return states, dict(prior_updates=audit["updates"], total_updates=updates, phases=receipts,
                        source_paths_sha256=floor.digest(PREVIOUS / "evidence.json"))


def compare():
    observation, evidence, source, pinned, pads = observe()
    if not observation["eligible"]:
        return dict(observation=observation, release=None)
    states, preparations = prepared(evidence, source, pinned, pads)
    _, tiles, controls = archive.first.prelock.controls()
    benchmark, benchmark_receipt = archive.first.support()
    goals, gates = archive.zero.backwards(tiles)
    assert list(goals) == [7630] and len(goals[7630]) == 56
    for state in states.values():
        state.update(movie=observation["movie"], movie_sha256=observation["movie_sha256"])
    archive.MAX_MOVES, archive.MAX_WIDTH, archive.MAX_SECONDS = 12_000_000, 150_000, 90
    release = archive.search(0, goals, {(0, LAND): states}, benchmark.x)
    release.pop("earliest_archived_supports")
    result = dict(observation=observation, preparations=preparations, controls=controls,
                  benchmark=benchmark_receipt, gates=gates, release=release)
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
