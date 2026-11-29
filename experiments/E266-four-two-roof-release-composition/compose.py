#!/usr/bin/env python3
"""Compose stock 4-2 roof releases and contact-aware falls from archived models."""

import argparse
from collections import Counter, defaultdict
from functools import lru_cache
import json
from pathlib import Path
import sys


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
OUT = ROOT / "local/experiments/E266"
sys.path.insert(0, str(ROOT / "experiments/E145-four-two-roof-corner-contact"))
import corner  # noqa: E402


roof = corner.roof
MAX_STATES = 1_000_000
MAX_ADVANCES = 60_000_000
MAX_LATE_ADVANCES = 30_000_000
LATE_RELEASES = range(7631, 7633)
LAND_END = 7662
ARCHIVED_BOUND = 813 * 16 + 12
GRAVITY = 144
RIGHT_PIPE = range(916 * 16, 957 * 16)


@lru_cache(maxsize=None)
def until_pipe(y, speed, force, remainder):
    """Elapsed updates to the pipe height when there is no roof relanding."""
    elapsed = 0
    while y < 128:
        whole, remainder = divmod(remainder + force, 256)
        y += speed + whole
        increase, force = divmod(force + GRAVITY, 256)
        speed += increase
        if speed >= 4 and force >= 128:
            speed, force = 4, 0
        elapsed += 1
    return elapsed


@lru_cache(maxsize=None)
def relaxed_displacement(frame, raw, elapsed):
    """Grant an immediate positive-speed reset and free one-pixel corrections."""
    distance = 0
    speed = min(0, raw)
    cap = 40 if raw < -24 else 24
    for _ in range(elapsed):
        speed = max(-cap, speed - 2)
        distance += min(-16, speed)
    return roof.optimistic_x(frame + elapsed, distance, speed)


def can_match(frame, pose):
    x, motion, _, y, speed, force, remainder, _ = pose
    elapsed = until_pipe(y, speed, force, remainder)
    return (frame + elapsed <= LAND_END
            and x + relaxed_displacement(frame, motion[0], elapsed) <= ARCHIVED_BOUND)


@lru_cache(maxsize=None)
def late_release_displacement(frame, raw, elapsed):
    braking_updates = (raw + 1) // 2
    assert 0 < braking_updates <= elapsed
    east = sum(raw - 2 * update for update in range(1, braking_updates))
    slow_speed = raw - 2 * braking_updates
    return (east - 16 + relaxed_displacement(frame + braking_updates, slow_speed,
                                             elapsed - braking_updates))


def late_can_match(frame, pose):
    x, motion, _, y, speed, force, remainder, _ = pose
    elapsed = until_pipe(y, speed, force, remainder)
    return x + late_release_displacement(frame, motion[0], elapsed) <= ARCHIVED_BOUND


def validate_late_geometry(tiles):
    right_wall = 992
    side_reach = 13
    for y in range(32, 161, 16):
        assert not any(tiles[x // 16, y // 16] for x in (960, 976))
        assert tiles[right_wall // 16, y // 16]
    elapsed = until_pipe(32, 0, 0, 248)
    assert elapsed == 28
    release_max = roof.EDGE - 1 + 40
    wall_contact = (right_wall - side_reach) * 16
    wall_updates = (wall_contact - release_max + 39) // 40
    assert wall_updates == 8
    projected = {
        frame: (wall_contact - 16 - 24 * (elapsed - wall_updates)
                - 40 * (roof.DEADLINE - frame - elapsed))
        for frame in LATE_RELEASES
    }
    assert projected == {7631: 820 * 16 + 8, 7632: 823 * 16}
    assert min(projected.values()) > ARCHIVED_BOUND
    return dict(release_max_ticks=release_max, wall_updates=wall_updates,
                air_updates_to_pipe=elapsed, wall_reset_projection_ticks=projected)


def summarize(frame, state, release, prefix, fall, contact):
    x, motion, player_state, y, speed, force, fraction, bits = state
    return dict(frame=frame, x_ticks=x, motion=list(motion), player_state=player_state, y=y,
                y_speed=speed, y_force=force, y_fraction=fraction, collision_bits=bits,
                release=release, grounded_masks=list(prefix), falling_masks=list(fall),
                contact=contact, deadline_ticks=roof.optimistic_x(frame, x, motion[0]))


def search_cohort(release, starts, vertical, tiles, allowance, max_states, late):
    active = {}
    pruned = 0
    for x, motion, prefix in starts:
        state = (x, motion, 2, *vertical, 255)
        if late:
            assert roof.EDGE <= x <= roof.EDGE - 1 + 40 and 0 < motion[0] == motion[2] <= 40
        if can_match(release, state) and (not late or late_can_match(release, state)):
            active[(state, False)] = (prefix, b"")
        else:
            pruned += 1
    admitted = len(active)
    peak = admitted
    advances = 0
    support_counts = Counter()
    best = {}
    interruption = ""
    for frame in range(release + 1, LAND_END + 1):
        following = {}
        for (state, contact), (prefix, fall) in active.items():
            options = range(4) if state[3] < 56 else (2,)
            for raw in options:
                if advances == allowance:
                    interruption = f"advance limit on {frame}"
                    break
                advances += 1
                after = corner.step(state, raw, tiles, GRAVITY)
                if after is None:
                    continue
                touched = contact or after[-1] != 255
                if after[2] == 0:
                    if after[3] == 128 and after[0] in RIGHT_PIPE:
                        label = "contact" if touched else "clean"
                        projected = roof.optimistic_x(frame, after[0], after[1][0])
                        support_counts[label] += 1
                        if label not in best or projected < best[label]["deadline_ticks"]:
                            best[label] = summarize(frame, after, release, prefix,
                                                    fall + bytes((raw,)), touched)
                    continue
                if not can_match(frame, after):
                    pruned += 1
                    continue
                key = after, touched
                if key not in following:
                    if len(following) == max_states:
                        interruption = f"state limit on {frame}"
                        break
                    following[key] = prefix, fall + bytes((raw,))
            if interruption:
                break
        peak = max(peak, len(following))
        if interruption or not following:
            break
        active = following
    return dict(release=release, roots=len(starts), admitted=admitted, pruned=pruned,
                advances=advances, peak=peak, interruption=interruption,
                support_counts=dict(support_counts), best=best)


def model_inputs():
    ram, tiles, source_hash = roof.control()
    checks = corner.validate(tiles, ram)
    for f in range(7631, 7659):
        assert can_match(f, corner.pose(ram[f])), f
    assert late_can_match(7631, corner.pose(ram[7631]))
    initial = roof.pose(ram[roof.BRANCH])
    assert initial[2:] == (0, 32, 0, 0, 248)
    return initial, tiles, source_hash, checks


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("check", "screen", "late"))
    parser.add_argument("--advances", type=int)
    parser.add_argument("--states", type=int, default=MAX_STATES)
    parser.add_argument("--out", type=Path)
    args = parser.parse_args()
    late = args.action == "late"
    limit = MAX_LATE_ADVANCES if late else MAX_ADVANCES
    allowance = args.advances if args.advances is not None else limit
    out = args.out or OUT / ("late-composition.json" if late else "composition.json")
    assert 0 < allowance <= limit and 0 < args.states <= MAX_STATES
    initial, tiles, source_hash, checks = model_inputs()
    print(json.dumps(checks), flush=True)
    if args.action == "check":
        print(json.dumps(validate_late_geometry(tiles)), flush=True)
        return

    releases, history, grounded_advances = roof.release_states(initial)
    calibration = json.loads((roof.HERE / "evidence.json").read_text())["model"]
    assert len(releases) == calibration["releases"]
    assert grounded_advances == calibration["transitions"]
    cohorts = defaultdict(list)
    for (frame, x, motion), prefix in releases.items():
        cohorts[frame].append((x, motion, prefix))
    del releases
    report = dict(control_trace_sha256=source_hash, checks=checks, grounded=grounded_advances,
                  release_history=history, releases=sum(map(len, cohorts.values())),
                  maximum_advances=allowance, maximum_states=args.states,
                  archived_bound_ticks=ARCHIVED_BOUND, cohorts=[])
    if late:
        report["late_geometry"] = validate_late_geometry(tiles)
        cohorts = {frame: cohorts[frame] for frame in LATE_RELEASES}
    out.parent.mkdir(parents=True, exist_ok=True)
    total = 0
    for frame, starts in sorted(cohorts.items()):
        if total >= allowance:
            break
        result = search_cohort(frame, starts, initial[3:], tiles,
                               allowance - total, args.states, late)
        total += result["advances"]
        report["cohorts"].append(result)
        out.write_text(json.dumps(report, indent=2) + "\n")
        print(json.dumps(result), flush=True)


if __name__ == "__main__":
    main()
