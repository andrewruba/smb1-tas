#!/usr/bin/env python3
"""Compare two ways of jumping onto Mario's next stair contact in 4-2."""

import argparse
from itertools import product
from pathlib import Path

from scout import ACTIVE, MOVIE, MOVIE_SHA256, RUN, digest, edits_for, run


END = 7586
LOWER = Path(__file__).with_name("candidates") / "lower-step.fm2"
LOWER_SHA256 = "f41f8917417f3651737a3d95828093b3cce4f7a996c7897861b730f5927ca4e2"
LEFT_B = ".L....B."
B_ONLY = "......B."


def early_jumps():
    branch = 7535
    actions = {"run": "R.....BA", "neutral": ".......A", "left": ".L....BA"}
    brakes = [(0, 0), *product((7546, 7550, 7554), (3, 6))]
    for jump, hold, (name, mask), (brake, width) in product(
            range(7536, 7542), (1, 2, 3, 4, 5, 6, 8), actions.items(), brakes):
        pads = dict.fromkeys(range(branch + 1, END + 1), RUN)
        for frame in range(jump, jump + hold):
            pads[frame] = mask
        for frame in range(brake, brake + width):
            pads[frame] = LEFT_B[:-1] + pads[frame][-1]
        yield f"j{jump}h{hold}-{name}-b{brake}h{width}", pads


def cached_jumps():
    branch = 7525
    brakes = [(0, 0), (7559, 1), (7560, 1), (7561, 2), (7562, 1), (7562, 2),
              (7563, 1), (7564, 1), (7564, 2), (7565, 1), (7566, 1)]
    for omit, hold, coast, (brake, width) in product((0, 9, 12, 13, 14), (2, 4, 5, 6, 8), (1, 3), brakes):
        if coast > hold:
            continue
        pads = dict.fromkeys(range(branch + 1, END + 1), RUN)
        for frame in range(7541 - omit, 7541):
            pads[frame] = B_ONLY
        for frame in range(7526, 7529):
            pads[frame] = pads[frame][:-1] + "A"
        pads[7541] = LEFT_B
        for frame in range(7542, 7542 + hold):
            pads[frame] = "......BA" if frame < 7542 + coast else "R.....BA"
        for frame in range(brake, brake + width):
            pads[frame] = LEFT_B
        if brake:
            for frame in range(brake + width, brake + width + 2):
                pads[frame] = B_ONLY
        yield f"f{omit}-h{hold}c{coast}-b{brake}h{width}", pads


def plan(mode):
    branch = 7535 if mode == "early" else 7525
    schedules = early_jumps() if mode == "early" else cached_jumps()
    trials = [dict(id=name, edits=list(edits_for(pads))) for name, pads in schedules]
    top = {**ACTIVE, "0x006d": 2, "0x0086": {"min": 238, "max": 255},
           "0x001d": 0, "0x00ce": 48}
    conditions = {
        "top_stair": top,
        "inner_support": {**top, "0x0086": {"min": 254, "max": 255}},
        "chamber": {**ACTIVE, "0x006d": 3, "0x0086": {"min": 16, "max": 70},
                    "0x00ce": {"min": 64, "max": 176}},
    }
    return dict(
        schema_version=2, branch_frame=branch, end_frame=END, trials=trials,
        milestones=[dict(id=name, kind="diagnostic", start_frame=7544, end_frame=END, when=when)
                    for name, when in conditions.items()],
        trace_windows=[dict(start_frame=first, end_frame=last) for first, last in
                       ((7538, 7545), (7557, 7575), (END, END))],
        references={}, continuations=[],
        limits=dict(max_episodes=len(trials) + 1,
                    max_emulated_frames=branch + (len(trials) + 2) * (END - branch)),
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=("early", "cached"))
    mode = parser.parse_args().mode
    movie, expected = (LOWER, LOWER_SHA256) if mode == "early" else (MOVIE, MOVIE_SHA256)
    assert digest(movie) == expected
    run(f"hop-{mode}", movie, plan(mode))


if __name__ == "__main__":
    main()
