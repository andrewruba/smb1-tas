#!/usr/bin/env python3
"""Check exact controller recovery from the new E341 rising-side stops."""

import argparse
from collections import defaultdict
from dataclasses import replace
import csv
import json
from pathlib import Path
import sys

import prestop

ROOT = prestop.ROOT
OUT = prestop.OUT
RUN = OUT / "scout-001"
sys.path.insert(0, str(ROOT / "experiments/E220-four-two-upper-side-timer"))
import side

hold = side.hold
MAX_ADVANCES, MAX_STATES = 8_000_000, 120_000
FINAL = 6943
TARGET = 132 * 16


def load_roots():
    run = json.loads((RUN / "run.json").read_text())
    trace = RUN / "trace.csv"
    assert run["status"] == "complete" and run["counters"]["control_replays"] == 1
    assert run["outputs_sha256"][trace.name] == hold.digest(trace)
    observations = defaultdict(dict)
    with trace.open(newline="") as stream:
        for row in csv.DictReader(stream):
            frame = int(row["frame"])
            if 6913 <= frame <= FINAL:
                observations[row["episode_id"]][frame] = bytes.fromhex(row["ram_hex"])
    roots = {}
    for episode, samples in observations.items():
        for frame in (6913, 6914):
            ram = samples[frame]
            pose, camera, timer = side.state(ram)
            if (camera, timer, ram[0xce], ram[0x9f], pose.speed, pose.collision) != (676, 16, 57, 254, 0, 254):
                continue
            if not 787 * 16 <= pose.x16 < 788 * 16:
                continue
            assert all(ram[address] == 0 for address in (0x723, 0x3a1, 0x704))
            movie = RUN / "candidates" / f"{episode}.fm2"
            assert hold.digest(movie) == run["candidate_sha256"][movie.name]
            roots.setdefault((frame, (pose, camera, timer)), (movie, samples))
    assert roots
    return roots


def dry_profile(branch):
    launch = branch - 13
    current = (112, *prestop.handoff.gravity.leap(25)[1:])
    frames = {}
    for frame in range(launch, FINAL + 1):
        current = prestop.handoff.gravity.fall(current, frame < launch + 11)
        frames[frame] = current
        if current[0] >= 112 and current[1] >= 0:
            break
    assert frames[branch][0:2] == (57, -2)
    return frames, max(frames)


def update(before, raw, frame, arc, floor, tiles):
    if frame > floor:
        moved, camera, timer = hold.advance(before, raw)
        if not moved.state and not any(800 <= moved.x16 // 16 + probe < 832 for probe in (3, 12)):
            return None
        return moved, camera, timer
    moved, camera, timer = hold.advance(before, raw)
    y, vy, *_ = arc[frame]
    if not (780 <= moved.x16 // 16 < 817):
        return None
    hit = prestop.handoff.probe(tiles, moved.x16, y, vy >= 0)
    if frame == floor:
        if hit != "foot" or not 112 <= y <= 116:
            return None
        return replace(moved, state=0), camera, timer
    if hit in ("head", "foot"):
        return None
    direction = moved.moving if hit == "deep" else {"left": 2, "right": 1}.get(hit)
    if direction is not None:
        stopped = moved.speed >= 0 if direction == 1 else moved.speed <= 0
        moved = hold.contact.physics.impede(moved, direction)
        if stopped:
            timer = 16
    return moved, camera, timer


def validate(roots, tiles):
    matched = exclusions = 0
    for (branch, state), (_, observations) in roots.items():
        arc, floor = dry_profile(branch)
        for frame in range(branch + 1, min(floor + 1, FINAL + 1)):
            ram = observations[frame]
            if state[2] <= 1:
                break
            actual = side.state(ram)
            prediction = update(state, ram[0x6fc], frame, arc, floor, tiles)
            if prediction is None:
                exclusions += 1
                break
            assert prediction == actual, (frame, prediction, actual)
            if frame < floor:
                assert (ram[0xce], prestop.handoff.carry.signed(ram[0x9f])) == arc[frame][:2]
            else:
                assert (ram[0xce], ram[0x9f]) == (112, 0)
            matched += 1
            state = actual
    return dict(matched=matched, altered_arcs=exclusions)


def recover(roots, tiles):
    grouped = defaultdict(dict)
    for (branch, state), (movie, observations) in roots.items():
        grouped[branch][state] = movie, b""
    advances = peak = exclusions = terminal_count = inward_contacts = 0
    best_inward = None
    leading = {}
    for branch, active in grouped.items():
        arc, floor = dry_profile(branch)
        for frame in range(branch + 1, FINAL + 1):
            following = {}
            for state, (movie, masks) in active.items():
                pose, _, timer = state
                if pose.state:
                    options = side.AIR
                else:
                    options = hold.GROUND + (tuple(mask | 128 for mask in side.AIR) if timer <= 5 else ())
                for raw in options:
                    advances += 1
                    assert advances <= MAX_ADVANCES
                    result = update(state, raw, frame, arc, floor, tiles)
                    if result is None:
                        exclusions += 1
                        continue
                    changed, cam, count = result
                    path = masks + bytes((raw,))
                    if (frame in arc and 53 <= arc[frame][0] <= 63 and arc[frame][1] >= 0
                            and changed.collision == 253 and count == 16
                            and changed.x16 > pose.x16 and changed.x16 // 16 < 798):
                        inward_contacts += 1
                        if best_inward is None or changed.x16 > best_inward["x"] * 16:
                            best_inward = dict(branch=branch, frame=frame, x=changed.x16 / 16, camera=cam,
                                               y=arc[frame][0], speed=changed.speed,
                                               movie=str(movie.relative_to(ROOT)), masks=list(path))
                    if count <= 1:
                        if count == 0:
                            continue
                        terminal_count += 1
                        gap = changed.x16 - 16 * cam
                        projected = changed.x16 + hold.optimistic(changed.speed, prestop.BRIDGE - frame)
                        key = frame, gap, changed.speed, changed.state
                        leading.setdefault(key, dict(branch=branch, frame=frame, x=changed.x16 / 16, camera=cam,
                                                     gap=gap / 16, speed=changed.speed, state=changed.state,
                                                     projected_bridge_x=projected / 16,
                                                     movie=str(movie.relative_to(ROOT)), masks=list(path)))
                        continue
                    # After the last upper side band the contact timer cannot
                    # refresh again, so the two-unit estimate can prune safely.
                    if (frame in arc and arc[frame][0] > 71) or frame > floor:
                        if changed.x16 + hold.optimistic(changed.speed, count - 1) < 16 * (cam + 126):
                            continue
                    following.setdefault(result, (movie, path))
            active = following
            peak = max(peak, len(active))
            assert peak <= MAX_STATES
            if not active:
                break
        assert not active, (branch, len(active))
    ranked = sorted(leading.values(), key=lambda row: (-row["gap"], -row["projected_bridge_x"]))
    passes = [row for row in ranked if row["gap"] * 16 >= TARGET and row["projected_bridge_x"] * 16 >= prestop.PACE]
    return dict(advances=advances, peak=peak, exclusions=exclusions, terminal=terminal_count,
                distinct_leads=len(ranked), inward_contacts=inward_contacts, best_inward=best_inward,
                passing=passes, ranked=ranked[:8])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("check", "screen"))
    arguments = parser.parse_args()
    roots = load_roots()
    tiles, _, _ = prestop.handoff.controls()
    report = dict(roots=len(roots), controls=validate(roots, tiles))
    if arguments.stage == "screen":
        report["exact"] = recover(roots, tiles)
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
