#!/usr/bin/env python3
"""Start the exact stock NES 4-2 roof turn from earlier measured cap poses."""

import argparse
from importlib.util import module_from_spec, spec_from_file_location
import json
from pathlib import Path


HERE = Path(__file__).resolve().parent
EXP = HERE.parent
OUT = HERE.parents[1] / "local/experiments/E591"
E587 = EXP / "E587-four-two-all-cap-roof-turn-forces"
FIRST, LAST = 7609, 7661
DATES = {7630: (7658, 15061), 7631: (7659, 15004), 7632: (7660, 14969), 7633: (7661, 14929)}

spec = spec_from_file_location("cap_turn", E587 / "cap_forces.py")
older = module_from_spec(spec)
spec.loader.exec_module(older)
carry, turn, earlier, roof, stairs = older.carry, older.turn, older.earlier, older.roof, older.stairs


def authenticate(play):
    pinned, tiles, paths, donor, proof = older.controls(False)
    known = carry.load(E587 / "evidence.json")["controls"]
    assert proof["transfer_trace_sha256"] == known["transfer_trace_sha256"]
    assert proof["transfer_movie_sha256"] == known["transfer_movie_sha256"]
    assert (carry.x16(pinned[FIRST]), pinned[FIRST][0xce], pinned[FIRST][0x1d], pinned[FIRST][0x57]) == (
        14633, 32, 0, 40)
    assert carry.camera(pinned[FIRST]) == 770 and pinned[FIRST][0x6d6] == 6
    earlier.OUT = OUT
    extended, trace = earlier.original_start(older.CONTROL, "preturn-through-7661", FIRST, LAST, play)
    assert all(extended[f] == pinned[f] for f in range(FIRST, LAST))
    assert roof.terrain(extended[LAST]) == tiles
    assert stairs.wall.step(stairs.pose(extended[LAST-1]), extended[LAST][0x6fc]) == stairs.pose(extended[LAST])
    return pinned | extended, tiles, paths, donor, dict(earlier_trace_sha256=trace,
                       initial=carry.pose(FIRST, extended[FIRST]), e587_control_sha256=known["transfer_movie_sha256"],
                       terrain_sha256=proof["terrain_sha256"])


def run(play):
    observed, tiles, paths, donor, proof = authenticate(play)
    older.OUT, older.FIRST, older.DATES = OUT, FIRST, DATES
    turn.HERE, turn.OUT, turn.FIRST, turn.DATES = HERE, OUT, FIRST, DATES
    earlier.START = FIRST
    roots, physical = older.cap_phases(observed, paths, play)
    controls = older.measured_force_control(roots, donor, donor, tiles)
    reports, candidates = {}, []
    for release, (date, _) in DATES.items():
        report, winner = older.compare(roots, observed, tiles, release, controls if release == 7631 else None)
        reports[release] = report
        if winner:
            candidates.append((turn.projection(winner[1][0], date), date, release, winner))
    pinned = None
    if candidates:
        _, _, release, (force, pose, path) = min(candidates)
        movie, ram = roots[force]
        pinned = turn.verify(f"early-brake-{force}", movie, observed | {FIRST: ram}, release, (pose, path), play)
    return dict(controls=proof, physical=physical, comparisons=reports, pinned=pinned)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--play", action="store_true")
    OUT.mkdir(parents=True, exist_ok=True)
    print(json.dumps(run(parser.parse_args().play), indent=2))
