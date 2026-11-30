#!/usr/bin/env python3
"""Verify the fixed early A2 reland and compare its 248-signature releases."""

import argparse
import importlib.util
import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "local/experiments/E406"
E405 = ROOT / "experiments/E405-four-two-early-left-roof-reland/early_reland.py"
spec = importlib.util.spec_from_file_location("early_left_control", E405)
earlier = importlib.util.module_from_spec(spec)
spec.loader.exec_module(earlier)
left, floor, stairs, archive = earlier.left, earlier.floor, earlier.stairs, earlier.archive
stairs.OUT = floor.OUT = OUT
ROOT_FRAME, LAND = 7546, 7569


def observe():
    prior = floor.load(earlier.PREVIOUS / "evidence.json")
    observation = prior["observation"]
    source, pin = stairs.pinned(earlier.SOURCE_TRACE, earlier.SOURCE, left.TURN - 1, ROOT_FRAME)
    assert pin == observation["changed_trace_sha256"] and floor.digest(earlier.SOURCE) == observation["changed_movie_sha256"]
    terrain = stairs.setup_terrain()
    assert terrain == observation["terrain_sha256"]
    root = stairs.pose(source[ROOT_FRAME])
    assert (root.x / 16, root.y, root.state, root.fraction, root.fall, root.sides) == (757.0625, 32, 0, 56, 144, 3)
    assert root.motion == (40, 164, 40, 2, 1, True, 0) and not root.previous_a
    assert all(not stairs.wall.solid(x, y) for x in range(752, 833, 16) for y in (32, 48))
    assert all(stairs.wall.solid(x, 64) for x in range(768, 833, 16))

    pads = {f: 65 for f in range(ROOT_FRAME + 1, LAND + 1)}
    pads[ROOT_FRAME + 1], pads[ROOT_FRAME + 2] = 193, 192
    trial = stairs.edited_trial("a2-coast", pads, stairs.movie_pads(earlier.SOURCE))
    native = stairs.run_native("reland", earlier.SOURCE, ROOT_FRAME, LAND, [trial], 10_000)["a2-coast"]
    assert native[ROOT_FRAME] == source[ROOT_FRAME]
    floor.compare_control(native)
    movie = floor.movie_for("reland", "a2-coast")
    pinned, trace_sha = floor.pin(movie, "fceux-reland-001", ROOT_FRAME, LAND)
    assert pinned == native
    poses = {f: floor.describe(f, pinned[f]) for f in (ROOT_FRAME, ROOT_FRAME + 1, ROOT_FRAME + 2, LAND)}
    end = stairs.pose(pinned[LAND])
    first_ground = next(f for f in range(ROOT_FRAME + 1, LAND + 1) if pinned[f][0x1D] == 0)
    signatures = archive.jump.envelope.falls.signature
    eligible = (first_ground == LAND and (end.x / 16, end.y, end.fraction, end.fall, end.sides) == (814.5625, 32, 248, 144, 3)
                and end.motion == (40, 212, 40, 2, 1, True, 0) and signatures(end.fraction) == signatures(248))
    result = dict(source_sha256=floor.digest(earlier.SOURCE), source_trace_sha256=pin, terrain_sha256=terrain,
                  movie=str(movie.relative_to(ROOT)), movie_sha256=floor.digest(movie), trace_sha256=trace_sha,
                  poses=poses, matched_samples=len(pinned), eligible=eligible,
                  native_counters=floor.load(OUT / "reland-001/run.json")["counters"])
    floor.report(OUT / "observation.json", result)
    return result, prior, source, pinned, pads


def match():
    observation, prior, source, pinned, pads = observe()
    if not observation["eligible"]:
        return dict(observation=observation, release=None)
    original, original_pads, _, _, _ = left.phase.pinned_arrival()
    paths, prep = left.preparations(original, original_pads, source)
    assert json.loads(json.dumps(paths)) == prior["paths"] and prep == prior["preparation"]
    variants, phase_map = {}, {}
    updates = prep["updates"]
    root = stairs.pose(pinned[ROOT_FRAME])
    measured = {f: stairs.pose(ram) for f, ram in pinned.items()}
    for force, path in paths.items():
        p = root._replace(motion=(root.motion[0], force, *root.motion[2:]))
        for f in range(ROOT_FRAME + 1, LAND + 1):
            p = stairs.wall.step(p, pads[f])
            expected = measured[f]
            assert p == expected._replace(motion=(expected.motion[0], p.motion[1], *expected.motion[2:])), (f, force)
            updates += 1
        carried = p.motion[1]
        assert carried == (force + 48) % 256
        phase_map[carried] = force
        variants[p.x, p.motion] = dict(movie=observation["movie"], movie_sha256=observation["movie_sha256"],
                                       roof_force=force, toggles=path)
    assert len(variants) == 64 and updates <= 20_000

    _, tiles, controls = archive.first.prelock.controls()
    benchmark, benchmark_receipt = archive.first.support()
    goals, fall = archive.first.phases.grounded.backward_falls(tiles)
    assert {date: len(rows) for date, rows in goals.items()} == {7630: 416, 7631: 528}
    archive.MAX_MOVES, archive.MAX_WIDTH, archive.MAX_SECONDS = 45_000_000, 220_000, 120
    release = archive.search(248, goals, {(248, LAND): variants}, benchmark.x)
    release.pop("earliest_archived_supports")
    preparations = dict(prior_updates=prep["updates"], total_updates=updates, phases=phase_map,
                        source_paths_sha256=floor.digest(earlier.PREVIOUS / "evidence.json"))
    result = dict(observation=observation, preparations=preparations, controls=controls,
                  benchmark=benchmark_receipt, fall_gates=fall, release=release)
    floor.report(OUT / "screen.json", result)
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("observe", "compare"))
    args = parser.parse_args()
    result = observe()[0] if args.stage == "observe" else match()
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
