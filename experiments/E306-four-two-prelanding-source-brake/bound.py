#!/usr/bin/env python3
"""Check ordinary source-pipe steering before the final descent lands."""

import argparse
import json
from pathlib import Path
import sys


ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "experiments/E210-four-two-airborne-source-entry"))
sys.path.insert(0, str(ROOT / "experiments/E288-four-two-wide-clip-transfer"))
from compare import SEEDS, check, samples
from entry import LEFT_EDGE, STATE_LIMIT, TRANSITION_LIMIT, input_class, movement, options, position, step


START, FIRST_LATCH, DEADLINE = 7142, 7158, 7160
ROOTS = {"remake": (1311 * 16, 1179), "wide": (1310 * 16 + 8, 1177)}


def controls():
    anchors = check()
    observations = {}
    for name, (expected_x, expected_camera) in ROOTS.items():
        anchor, _ = anchors[name]
        data, trace_hash = samples(name, anchor)
        root = data[START]
        camera = 256 * root[0x71A] + root[0x71C]
        assert (position(root), camera, root[0xCE], root[0x1D]) == (expected_x, expected_camera, 94, 1)
        assert movement(root)[:5] == (40, 216, 40, 1, 1)
        for frame in range(START + 1, DEADLINE + 1):
            previous, current = data[frame - 1], data[frame]
            assert previous[0x490] == 255 and previous[0x704] == 0, (name, frame)
            pad = current[0x6FC]
            grounded = previous[0x1D] == 0
            new_jump = bool(pad & ~previous[0x0D] & 128)
            expected = step(movement(previous), *input_class(pad, grounded, grounded and not new_jump))
            assert expected == movement(current), (name, frame)
            assert position(previous) + expected[0] == position(current), (name, frame)
        observations[name] = dict(movie_sha256=SEEDS[name][2], trace_sha256=trace_hash,
                                  x=expected_x / 16, camera=camera, y=94, movement=movement(root),
                                  matching_updates=DEADLINE - START)
    assert observations["remake"]["movement"] == observations["wide"]["movement"]
    return observations


def screen(observations):
    # The roots have identical horizontal movement state. Compare one relative
    # position envelope, then translate it by each recorded starting X.
    frontier = {observations["remake"]["movement"]: 0}
    transitions = 0
    coverage = []
    for frame in range(START + 1, DEADLINE + 1):
        best = None
        following = {}
        for state, covered in frontier.items():
            if frame >= FIRST_LATCH:
                latch_options = options(state, True)
                transitions += len(latch_options)
                for after in latch_options:
                    speed = after[0]
                    if speed < 16:
                        required_column_bound = covered + min(speed, 0)
                        if best is None or required_column_bound > best:
                            best = required_column_bound
            if frame < DEADLINE:
                movement_options = options(state, False)
                transitions += len(movement_options)
                for after in movement_options:
                    displacement = covered + after[0]
                    if displacement > following.get(after, -1_000):
                        following[after] = displacement
        assert len(following) <= STATE_LIMIT and transitions <= TRANSITION_LIMIT, (frame, transitions)
        bounds = None
        if best is not None:
            bounds = {name: dict(x_for_column_test=(initial_x + best) / 16,
                                 rightmost_integer_column=(initial_x + best) // 16,
                                 x_margin_to_gate=(initial_x + best - LEFT_EDGE) / 16)
                      for name, (initial_x, _) in ROOTS.items()}
        coverage.append(dict(frame=frame, preceding_states=len(frontier), bounds=bounds))
        frontier = following
    return dict(controls=observations, pipe_left_edge=LEFT_EDGE // 16, transitions=transitions,
                coverage=coverage)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("check", "report"))
    args = parser.parse_args()
    observations = controls()
    print(json.dumps(observations if args.stage == "check" else screen(observations), indent=2))
