#!/usr/bin/env python3
"""Verify the earliest phase-248 roof arrival with leftward facing."""

import argparse
import importlib.util
import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
EXPERIMENTS = ROOT / "experiments"
OUT = ROOT / "local/experiments/E408"
E400 = EXPERIMENTS / "E400-four-two-west-pipe-lip-jump"
SOURCE = E400 / "candidates/west-lip-248-roof.fm2"
CENTER = 7484
TURN, TAKEOFF, LAND = 7521, 7522, 7546
COAST = tuple(range(7485, 7489))

spec = importlib.util.spec_from_file_location("earliest_left_phase", EXPERIMENTS / "E402-four-two-left-facing-zero-roof/left_roof.py")
left = importlib.util.module_from_spec(spec)
spec.loader.exec_module(left)
floor, stairs, archive = left.floor, left.stairs, left.archive
stairs.OUT = floor.OUT = OUT
left.TURN, left.TAKEOFF, left.LAND = TURN, TAKEOFF, LAND


def observe():
    stitched, _, _, _, prior_proof = left.phase.pinned_arrival()
    floor_data = {f: row for f, row in stitched.items() if f < TURN}
    source_rows = left.phase.inputs(SOURCE)
    assert source_rows[:TURN - 1] == left.phase.inputs(left.phase.MOVIE)[:TURN - 1]
    evidence = floor.load(E400 / "evidence-first.json")
    before, trace_sha = stairs.pinned(ROOT / "local/experiments/E400/fceux-roof-1-001", SOURCE, TURN - 1, LAND)
    stored = next(row for row in evidence["roofs"]["selected"] if row["phase"] == 248)
    assert trace_sha == stored["trace_sha256"]
    assert floor.digest(SOURCE) == stored["movie_sha256"] == evidence["retained_movies"]["248"]["sha256"]
    assert before[TURN - 1] == floor_data[TURN - 1]
    original = floor_data | before
    terrain = stairs.setup_terrain()
    assert terrain == evidence["first"]["control"]["terrain_sha256"]
    floor.compare_control({f: original[f] for f in range(CENTER, LAND + 1)})
    for date, x, y, force in ((7520, 692.0625, 96, 100), (7546, 757.0625, 32, 140)):
        p = stairs.pose(original[date])
        assert (p.x / 16, p.y, p.state, p.motion[:5]) == (x, y, 0, (40, force, 40, 1, 1))
    assert original[7533][0xCE] == 64 and original[7533][0x1D] == 0
    assert all(original[date][0x6FC] == 193 for date in (CENTER, *COAST, 7522, 7534, 7535))
    assert original[TURN][0x6FC] == 65

    edits = {f: 192 for f in COAST} | {TURN: 66}
    trial = stairs.edited_trial("early-left", edits, stairs.movie_pads(SOURCE))
    native = stairs.run_native("arrival", SOURCE, CENTER, LAND, [trial], 10_000)["early-left"]
    assert native[CENTER] == original[CENTER]
    floor.compare_control(native)
    movie = floor.movie_for("arrival", "early-left")
    pinned, pin = floor.pin(movie, "fceux-arrival-001", CENTER, LAND)
    assert pinned == native
    assert all(row[0x6FC] == edits.get(f, original[f][0x6FC]) for f, row in pinned.items())
    poses = {f: floor.describe(f, pinned[f]) for f in (CENTER, 7520, TURN, 7522, 7533, 7534, LAND)}
    end = stairs.pose(pinned[LAND])
    signature = archive.jump.envelope.falls.signature
    eligible = ((poses[7520]["force"], poses[TURN]["force"]) == (212, 4)
                and (end.x / 16, end.y, end.state, end.fraction, end.fall, end.sides) == (757.0625, 32, 0, 136, 144, 3)
                and end.motion == (40, 140, 40, 2, 1, True, 0)
                and signature(end.fraction) == signature(248)
                and all(stairs.pose(pinned[f]).x == stairs.pose(original[f]).x for f in pinned))
    result = dict(source_sha256=floor.digest(SOURCE), source_trace_sha256=trace_sha, stitched_controls=prior_proof["archives"],
                  terrain_sha256=terrain, movie=str(movie.relative_to(ROOT)), movie_sha256=floor.digest(movie),
                  trace_sha256=pin, poses=poses, eligible=eligible, matched_samples=len(pinned),
                  native_counters=floor.load(OUT / "arrival-001/run.json")["counters"])
    floor.report(OUT / "observation.json", result)
    return result, original, pinned


def preparations(original, pinned):
    old_pads = {f: ram[0x6FC] for f, ram in original.items()}
    motion, prior_changes = left.before_turn(original, old_pads)
    end_changes = left.after_turn(pinned)
    right = motion[TURN - 1][1]
    assert right[1] == 100
    before = left.rotations({right[1]: ()}, prior_changes)
    measured_turn = archive.turn.corner.pose(pinned[TURN])[1]
    measured_roof = archive.turn.corner.pose(pinned[LAND])[1]
    witness_force = archive.turn.corner.pose(pinned[TURN - 1])[1][1]
    assert witness_force == 212
    ready = {}
    checks = 0
    for force, toggles in before.items():
        trial = left.phase.move((right[0], force, *right[2:]), original[TURN - 1], pinned[TURN], 66)
        checks += 1
        if (trial[0], trial[2:]) == (measured_turn[0], measured_turn[2:]):
            ready[force] = toggles
    assert set(ready) == {force for force in before if force >= 208}
    all_right = {(measured_roof[1] + force - witness_force) % 256: path for force, path in ready.items()}
    paths = left.rotations(all_right, end_changes)
    controls = original | pinned
    for expected_force, path in paths.items():
        edits = set(path)
        x, state = motion[left.phase.FIRST]
        for f in range(left.phase.FIRST + 1, LAND + 1):
            raw = 66 if f == TURN else old_pads[f] ^ int(f in edits)
            state = left.phase.move(state, controls[f - 1], controls[f], raw)
            x += state[0]
            stock_x, stock_state = archive.turn.corner.pose(controls[f])[:2]
            assert (x, state[0], state[2:]) == (stock_x, stock_state[0], stock_state[2:]), (f, expected_force)
            checks += 1
        assert state[1] == expected_force
    assert len(paths) <= 64 and checks <= 30_000
    return paths, dict(before_turn=len(prior_changes), preturn_residues=len(before), compatible=sorted(ready),
                       between_jumps=sorted(end_changes), final_residues=len(paths), updates=checks,
                       maximum_toggles=max(map(len, paths.values()), default=0))


def compare():
    observation, original, pinned = observe()
    if not observation["eligible"]:
        return dict(observation=observation, release=None)
    paths, prep = preparations(original, pinned)
    x, measured = archive.turn.corner.pose(pinned[LAND])[:2]
    source_sha = floor.digest(SOURCE)
    roots = {}
    for force in range(0, 256, 4):
        motion = (measured[0], force, *measured[2:])
        roots[x, motion] = dict(movie=str(SOURCE.relative_to(ROOT)), movie_sha256=source_sha, force=force,
                                turn=TURN, toggles=paths.get(force), button_supported=force in paths)
    _, tiles, controls = archive.first.prelock.controls()
    benchmark, benchmark_receipt = archive.first.support()
    goals, fall = archive.first.phases.grounded.backward_falls(tiles)
    assert {date: len(rows) for date, rows in goals.items()} == {7630: 416, 7631: 528}
    archive.MAX_MOVES, archive.MAX_WIDTH, archive.MAX_SECONDS = 48_000_000, 225_000, 120
    release = archive.search(248, goals, {(248, LAND): roots}, benchmark.x)
    release.pop("earliest_archived_supports")
    result = dict(observation=observation, preparation=prep, paths=paths, controls=controls,
                  benchmark=benchmark_receipt, fall_gates=fall, release=release)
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
