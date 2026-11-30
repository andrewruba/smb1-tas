#!/usr/bin/env python3
"""Evaluate ordinary controller movements from the pinned 4-2 warp lock."""

import argparse
from importlib.util import module_from_spec, spec_from_file_location
import json
from pathlib import Path


HERE = Path(__file__).resolve().parent
EXP = HERE.parent
LOCAL = HERE.parents[1] / "local/experiments"
OUT = LOCAL / "E595"
E587 = EXP / "E587-four-two-all-cap-roof-turn-forces"
E591 = EXP / "E591-four-two-preturn-ground-brake"
FIRST, LAST = 7596, 7661
DATES = {7630: (7658, 15061), 7631: (7659, 15004), 7632: (7660, 14969), 7633: (7661, 14929)}
MAX_GROUND, MAX_WIDTH = 900_000_000, 5_000_000

spec = spec_from_file_location("cap_phases", E587 / "cap_forces.py")
older = module_from_spec(spec)
spec.loader.exec_module(older)
carry, earlier, roof, stairs, corner, turn = older.carry, older.earlier, older.roof, older.stairs, older.corner, older.turn
recover_from_layers = older.recover


def checked_roof(rows):
    """All ground poses before run-off remain over the same flat roof."""
    x = carry.x16(rows[FIRST])
    probes = 0
    for date in range(FIRST, max(DATES)):
        tiles = roof.terrain(rows[date])
        farthest = min(956, (x+40*(date-FIRST))//16)
        nearest = (earlier.EDGE-40*(max(DATES)-date))//16
        for position in range(nearest, farthest+1):
            assert any(tiles[((position+offset)//16, 4)] for offset in (3, 12))
            assert not any(tiles[((position+offset)//16, 3)] for offset in (2, 8, 13))
            probes += 1
    return probes


def authenticate():
    pinned, tiles, paths, donor, original = older.controls(False)
    e587 = carry.load(E587 / "evidence.json")["controls"]
    assert (original["transfer_movie_sha256"], original["transfer_trace_sha256"]) == (
        e587["transfer_movie_sha256"], e587["transfer_trace_sha256"])
    extended, trace = carry.pin_samples(older.CONTROL, LOCAL / "E591/fceux-preturn-through-7661-minimal")
    assert trace == carry.load(E591 / "evidence.json")["controls"]["earlier_trace_sha256"]
    assert all(pinned[f] == extended[f] for f in range(7609, LAST))
    control = pinned | extended
    previous, locked = control[FIRST-1], control[FIRST]
    assert (previous[0x6d6], locked[0x6d6], carry.camera(locked)) == (0, 6, 770)
    assert (carry.x16(locked), locked[0xce], locked[0x1d], locked[0x57]) == (14113, 32, 0, 40)
    count = checked_roof(control)
    return control, tiles, paths, donor, dict(warp_lock=carry.pose(FIRST, locked), flat_roof_samples=count,
                       e587_control_sha256=original["transfer_movie_sha256"],
                       e587_trace_sha256=original["transfer_trace_sha256"], e591_trace_sha256=trace)


def ground_search(roots, rows, release, support, target, expected, capture=False):
    x, _, _, *vertical, _ = corner.pose(rows[FIRST])
    anchor = x - 40*(release-FIRST)
    speeds = earlier.speed_grant()
    reverse = earlier.reverse_ground(x, release, support, target, speeds)
    layer = {}
    for _, ram in roots.values():
        position, motion = corner.pose(ram)[:2]
        layer[motion] = layer.get(motion, 0) | 1 << (position-anchor)
    history, widths = {FIRST: layer} if capture else {}, {}
    work, shifts = 0, 0
    for f in range(FIRST+1, release+1):
        choices = turn.previous.ground_input_classes(rows, f)
        masks = {speed: bits >> anchor for speed, bits in reverse[f].items()}
        following = {}
        for motion, locations in layer.items():
            work += locations.bit_count()*len(choices)
            for args in choices:
                step = roof.advance(motion, args)
                raw = step[0]
                assert raw in speeds[motion[0]]
                moved = locations << raw if raw >= 0 else locations >> -raw
                kept = moved & masks.get(raw, 0)
                shifts += 1
                if kept:
                    following[step] = following.get(step, 0) | kept
        widths[f] = sum(bits.bit_count() for bits in following.values())
        if expected:
            control_x, state = expected[f][:2]
            assert following[state] >> (control_x-anchor) & 1
        if work > MAX_GROUND or widths[f] > MAX_WIDTH:
            return [], history, anchor, dict(ground_moves=work, ground_shifts=shifts, ground_widths=widths, cutoff=f)
        if capture:
            history[f] = following
        layer = following
    starts = [(anchor + pos, motion, 2, *vertical, 255)
              for motion, bits in layer.items() for pos in turn.previous.bit_positions(bits)]
    return starts, history, anchor, dict(ground_moves=work, ground_shifts=shifts, ground_widths=widths,
                                        release_states=len(starts), cutoff=None)


def ground_for_comparison(*args):
    starts, _, anchor, proof = ground_search(*args)
    return starts, args, anchor, proof


def rebuild_ground(args, anchor, release, landing, rows):
    _, layers, checked_anchor, proof = ground_search(*args, capture=True)
    assert checked_anchor == anchor and proof["cutoff"] is None
    return recover_from_layers(layers, anchor, release, landing, rows)


def run(play):
    rows, tiles, paths, donor, proof = authenticate()
    older.OUT, older.FIRST, older.DATES = OUT, FIRST, DATES
    turn.HERE, turn.OUT, turn.FIRST, turn.DATES = HERE, OUT, FIRST, DATES
    earlier.OUT = OUT
    earlier.START = FIRST
    roots, preparation = older.cap_phases(rows, paths, play)
    expected = older.measured_force_control(roots, donor, donor, tiles)
    older.grounded, older.recover = ground_for_comparison, rebuild_ground
    reports, candidates = {}, []
    for day, (height, _) in DATES.items():
        result, leader = older.compare(roots, rows, tiles, day, expected if day == 7631 else None)
        reports[day] = result
        if leader:
            candidates.append((turn.projection(leader[1][0], height), height, day, leader))
    pinned = None
    if candidates:
        _, _, release, (force, pose, pads) = min(candidates)
        movie, start = roots[force]
        pinned = turn.verify(f"lock-force-{force}", movie, rows | {FIRST: start}, release, (pose, pads), play)
    return dict(controls=proof, preparation=preparation, comparisons=reports, pinned=pinned)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--play", action="store_true")
    OUT.mkdir(parents=True, exist_ok=True)
    print(json.dumps(run(parser.parse_args().play), indent=2))
