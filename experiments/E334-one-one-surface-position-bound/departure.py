#!/usr/bin/env python3
"""Bound Mario's first running position after the stock 1-1 bonus exit."""

import argparse
from dataclasses import asdict
from importlib.util import module_from_spec, spec_from_file_location
import json
from pathlib import Path
import sys


ROOT = Path(__file__).resolve().parents[2]
E216 = ROOT / "experiments/E216-one-one-bonus-first-hop/departure.py"
spec = spec_from_file_location("e216_departure", E216)
previous = module_from_spec(spec)
spec.loader.exec_module(previous)
sys.path.insert(0, str(ROOT / "experiments/E167-one-one-early-stair-input-screen"))
import screen_contact  # noqa: E402


physics = previous.model
TARGET = 2669 * 16 + 2
MAX_ADVANCES, MAX_LIVE = 24_000_000, 1_000_000


def terminal_summary(frontier):
    positions = {}
    for pose in frontier:
        move = pose.movement
        positions.setdefault(move.x16, set()).add((move.speed, move.cache, move.state, pose.y))

    def rank(entry):
        pose, pads = entry
        move = pose.movement
        return (-move.x16, -move.speed, -move.cache, (move.state, pose.y) != (0, 176),
                move.facing, move.force, pads)

    best = {}
    for pose, pads in sorted(frontier.items(), key=rank):
        move = pose.movement
        signature = (move.x16, move.speed, move.cache, move.state, pose.y, move.facing, move.force)
        best.setdefault(signature, dict(pose=asdict(pose), pads=list(pads)))
        if len(best) == 8:
            break
    return dict(terminal_poses=len(frontier), positions=[
        dict(x=x16 / 16, movement=[dict(raw=raw, cache=cache, state=state, y=y)
                                   for raw, cache, state, y in sorted(motion)])
        for x16, motion in sorted(positions.items())], witnesses=list(best.values()))


def search(start):
    front = {start: b""}
    ground_choices = {grounded: physics.choices(grounded) for grounded in (False, True)}
    advances = 0
    layers = []
    for frame in range(previous.START + 1, previous.END + 1):
        following = {}
        for pose, pads in front.items():
            for pad in ground_choices[pose.movement.state == 0]:
                if advances == MAX_ADVANCES or len(following) == MAX_LIVE:
                    return dict(complete=False, frame=frame, advances=advances, layers=layers,
                                partial_layer_poses=len(following), limit="advances or live poses")
                advances += 1
                moved = previous.move_before_contact(pose, pad)
                if moved.movement.x16 // 16 >= 2675 and 112 <= moved.y <= 141:
                    return dict(complete=False, frame=frame, advances=advances, layers=layers,
                                partial_layer_poses=len(following), limit="terrain corridor")
                after, engine = physics.contact(moved)
                assert engine == 8
                move = after.movement
                if move.x16 + previous.advance_bound(move.speed, previous.END - frame) >= TARGET:
                    if after not in following:
                        following[after] = pads + bytes((pad,))
        front = following
        layers.append(dict(frame=frame, poses=len(front), advances=advances))
        if not front:
            break
    return dict(complete=True, advances=advances, layers=layers, **terminal_summary(front))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("check", "model"))
    stage = parser.parse_args().stage
    previous.check_dependencies()
    previous.load_surface()
    assert screen_contact.physics is physics
    physics.motion = screen_contact.motion
    start, matched = previous.check_observations()
    report = dict(target_x=TARGET / 16, first_frame=previous.START, last_frame=previous.END,
                  control_updates=matched)
    if stage == "model":
        report.update(search(start))
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
