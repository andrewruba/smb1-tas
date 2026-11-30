#!/usr/bin/env python3
"""Measure relaxed westward room travel from pinned NES right-pipe supports."""

from functools import cache
from importlib.util import module_from_spec, spec_from_file_location
import json
from pathlib import Path


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
LOCAL = ROOT / "local/experiments"
E471 = HERE.parent / "E471-four-two-conditional-world-eight-return"
spec = spec_from_file_location("right_pipe_return", E471 / "return_path.py")
return_path = module_from_spec(spec)
spec.loader.exec_module(return_path)
restart, stairs = return_path.restart, return_path.stairs
CHECK, DEADLINE, CAP = 7670, 7710, 40
INCUMBENT, MOUTH = 815 * 16 + 3, 812 * 16 + 15
MAX_MOVES, MAX_WIDTH = 10_000_000, 150_000
UNREACHED = 16 * 2000
CHOICES = tuple(dict.fromkeys(args for _, args in (*restart.GROUND, *restart.LAUNCH, *restart.AIR)))
west_allowance = cache(restart.west_allowance)


def authenticate():
    tile, geometry = return_path.terrain()
    stock, e442, summary = return_path.controls(tile, geometry)
    e471_movie = E471 / "candidates/earlier-supported-return.fm2"
    e471, e471_hash = stairs.pinned(LOCAL / "E471/pin-e278-coast-2", e471_movie, 7653, 7940)
    proof = json.loads((E471 / "evidence.json").read_text())
    assert e471_hash == proof["earlier_support"]["pins"]["2"]["trace_sha256"]
    e434_movie = HERE.parent / "E434-four-two-west-return-subpixels/candidates/three-capped-coasts.fm2"
    e434, _ = stairs.pinned(LOCAL / "E434/fceux-e311-001", e434_movie, 7657, 7940)
    records = {"e122": (7659, stock), "e434": (7659, e434), "e442": (7657, e442), "e471": (7658, e471)}
    for name, (frame, trace) in records.items():
        assert all(trace[f][0x754] == 1 and trace[f][0x723] == 1 and trace[f][0x6d6] == 6
                   and not any(trace[f][0x0f:0x15]) and trace[f][0x704] == 0
                   for f in range(frame, DEADLINE + 1)), name
        assert all(trace[f][0x71a] * 256 + trace[f][0x71c] == 770
                   for f in range(frame, DEADLINE + 1)), name
        landing = stairs.pose(trace[frame])
        assert (landing.y, landing.state, landing.motion[0], landing.motion[4], landing.sides) == (128, 0, -24, 2, 3)
        for f in range(frame + 1, DEADLINE + 1):
            assert stairs.wall.step(stairs.pose(trace[f - 1]), trace[f][0x6fc]) == stairs.pose(trace[f]), (name, f)
        latch = next(f for f in range(DEADLINE + 1, DEADLINE + 3) if trace[f][0x0e] == 3)
        assert return_path.mouth(stairs.pose(trace[latch]), tile) and return_path.trim.world_eight(trace[latch])
        playable = next(f for f in range(latch + 1, 7941)
                        if trace[f][0x0e] == 8 and return_path.trim.world_eight(trace[f]))
        summary.setdefault(name, {}).update(landing_frame=frame, landing_x16=landing.x, motion=landing.motion,
                                           actual_x16_on_7710=stairs.pose(trace[DEADLINE]).x,
                                           actual_latch=latch, actual_playable=playable)
    summary["e471"]["sha256"] = e471_hash
    source, _ = return_path.trim.control("e122", 7150)
    source_latch = next(f for f in range(7151, 7163)
                        if source[f][0x0e] == 3 and source[f - 1][0x0e] == 8)
    assert (source_latch, source[source_latch][0x750], source[source_latch][0x751]) == (7161, 47, 0)
    summary["e122"]["actual_source_latch"] = source_latch
    return records, summary, tile


def scalar_moves():
    choices = {}
    for speed in range(-CAP, CAP + 1):
        reachable = set(range(max(-CAP, speed - 2), min(CAP, speed + 2) + 1))
        if abs(speed) > 24:
            reachable.add(24 if speed > 0 else -24)
        if abs(speed) < 11:
            reachable.update(range(-2, 3))
        choices[speed] = tuple(sorted(reachable))
    return choices


def correction_choices(moved):
    if moved >= 0:
        yield moved - 16
    if moved <= 0:
        yield moved + 16


def correction_tail(choices, frames):
    """Lower bound on displacement for at least one, or any number of, corrections."""
    table = [{speed: (UNREACHED, 0) for speed in choices}]
    checks = 0
    for _ in range(frames):
        previous = table[-1]
        current = {}
        for speed, options in choices.items():
            corrected, uncorrected = UNREACHED, UNREACHED
            for moved in options:
                later, any_tail = previous[moved]
                corrected = min(corrected, moved + later)
                uncorrected = min(uncorrected, moved + any_tail)
                checks += 2
                for displaced in correction_choices(moved):
                    corrected = min(corrected, displaced + previous[0][1])
                    checks += 1
            current[speed] = corrected, min(corrected, uncorrected)
        table.append(current)
    return table, checks


def check_opening_probes(records, tile, choices):
    """No contact clears a movement bit through the exact horizontal window."""
    profiles = ((-5, 40, 144), (-4, 30, 96), (-4, 32, 112))
    horizon = CHECK - min(frame for frame, _ in records.values())
    highest_y = 128
    for velocity, rising, falling in profiles:
        for held in range(1, horizon + 1):
            y, speed, force, fraction = 128, velocity, 0, 0
            for age in range(1, horizon + 1):
                whole, fraction = divmod(fraction + force, 256)
                y += speed + whole
                change, force = divmod(force + (rising if age <= held and speed < 0 else falling), 256)
                speed += change
                if speed >= 4 and force >= 128:
                    speed, force = 4, 0
                assert y < 128
                highest_y = min(highest_y, y)

    coverage = {}
    for name, (frame, trace) in records.items():
        pose = stairs.pose(trace[frame])
        active = {pose.motion[0]: (pose.x, pose.x)}
        swept_west, swept_east = pose.x, pose.x
        for date in range(frame + 1, CHECK + 1):
            following = {}
            for speed, (left, right) in active.items():
                for moved in choices[speed]:
                    prior_left, prior_right = following.get(moved, (UNREACHED, 0))
                    following[moved] = min(prior_left, left + moved), max(prior_right, right + moved)
            active = following
            west = min(pair[0] for pair in active.values())
            east = max(pair[1] for pair in active.values())
            if date < CHECK:
                assert all(tile(x + 3, 160) or tile(x + 12, 160)
                           for x in range(west // 16, east // 16 + 1))
            swept_west, swept_east = min(swept_west, west), max(swept_east, east)
        for x in range(swept_west // 16, swept_east // 16 + 1):
            assert not any(tile(x + 8, y + 18) or tile(x + 2, y + 24) or tile(x + 13, y + 24)
                           for y in range(highest_y, 129))
            assert not any(tile(x + 3, y + 32) or tile(x + 12, y + 32)
                           for y in range(highest_y, 128))
        coverage[name] = dict(westmost_x16=swept_west, eastmost_x16=swept_east)
    return dict(vertical_profiles=len(profiles) * horizon, highest_y=highest_y,
                lowest_y=128, coverage=coverage)


def protection_bound(frame, x, raw, choices, tail):
    """Allow first contact on every update through the end of the exact window."""
    active = {raw: x}
    best = (UNREACHED, None, None)
    checks = 0
    for date in range(frame + 1, CHECK + 1):
        following = {}
        for speed, position in active.items():
            for moved in choices[speed]:
                checks += 1
                following[moved] = min(following.get(moved, UNREACHED), position + moved)
                for displaced in correction_choices(moved):
                    checks += 1
                    outcome = position + displaced + tail[DEADLINE - date][0][1]
                    option = outcome, date, "west" if displaced < moved else "east"
                    if outcome < best[0]:
                        best = option
        active = following
    after, at, direction = best
    return dict(checks=checks, arbitrary_first_correction_x16=x + tail[DEADLINE - frame][raw][0],
                first_through_7670=dict(x16_on_7710=after, frame=at, direction=direction),
                right_clamp_grant_x16=979 * 16 - CAP * (DEADLINE - frame - 1))


def horizontal_bound(frame, x, starting, grant, tail):
    forces = (starting[1],) if not grant else range(0, 256, 4)
    facings = (starting[3],) if not grant else (1, 2, 3)
    active = {(starting[0], force, starting[2], facing, *starting[4:]): x
              for force in forces for facing in facings}
    movement, widths = 0, {}
    limit = INCUMBENT + 24
    for date in range(frame + 1, CHECK + 1):
        following = {}
        for motion, position in active.items():
            for args in CHOICES:
                movement += 1
                moved = restart.advance(motion, args)
                new_x = position + moved[0]
                remaining = DEADLINE - date
                correction, _ = tail[remaining][moved[0]]
                if new_x + min(west_allowance(moved[0], remaining), correction) > limit:
                    continue
                if new_x < following.get(moved, UNREACHED):
                    following[moved] = new_x
        assert len(following) <= MAX_WIDTH and movement <= MAX_MOVES, (date, len(following), movement)
        active = following
        widths[date] = len(active)
    if not active:
        return dict(checks=movement, widths=widths, position_cutoff_x16=limit, best=None)
    moves = [(position + west_allowance(motion[0], DEADLINE - CHECK), position, motion)
             for motion, position in active.items()]
    projected, position, motion = min(moves)
    corrected = min(position + tail[DEADLINE - CHECK][motion[0]][0] for motion, position in active.items())
    return dict(checks=movement, widths=widths, position_cutoff_x16=limit,
                best=dict(x16_on_7670=position, motion=motion, projected_x16_on_7710=projected),
                with_first_correction_after_7670_x16=corrected)


def main():
    records, controls, tile = authenticate()
    choices = scalar_moves()
    probes = check_opening_probes(records, tile, choices)
    tail, scalar_checks = correction_tail(choices, DEADLINE - min(frame for frame, _ in records.values()))
    bounds = {}
    for name, (frame, trace) in records.items():
        pose = stairs.pose(trace[frame])
        bounds[name] = dict(
            measured=horizontal_bound(frame, pose.x, pose.motion, False, tail),
            granted=horizontal_bound(frame, pose.x, pose.motion, True, tail),
            corrected=protection_bound(frame, pose.x, pose.motion[0], choices, tail),
        )
    checks = scalar_checks + sum(result["checks"] for group in bounds.values() for result in group.values())
    assert checks <= MAX_MOVES
    return dict(controls=controls, bounds=bounds, exact_window_probes=probes,
                scalar_tail_checks=scalar_checks, total_checks=checks,
                incumbent_x16=INCUMBENT, mouth_x16=MOUTH)


if __name__ == "__main__":
    print(json.dumps(main(), indent=2))
