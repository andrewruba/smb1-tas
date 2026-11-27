#!/usr/bin/env python3
"""Compare fresh running-class jumps from Mario's first upper wall support."""

import argparse
from itertools import product

from support import OUT, PLAY, RUN, digest, edits_for, run


BRANCH, END = 3571, 3587
SEEDS = {
    "forward": ("j3545h24-b3563h3", "2ec5d6321cd2a5628886a71c7b872d8650a523ae82272f3c5d798015d7d33952"),
    "aligned": ("j3545h25-b3564h4", "c84d7ed10b9de99d18245c789040377a86b749a14632bce6343c52afb5deda2b"),
}
DIRECTIONS = {"n": "........", "r": "R.......", "l": ".L......", "lr": "RL......"}
TAILS = {**DIRECTIONS, "rb": RUN}


def plan():
    trials = []
    for (label, direction), b, hold, (tail, mask) in product(
            DIRECTIONS.items(), (0, 1), range(1, 9), TAILS.items()):
        pads = dict.fromkeys(range(BRANCH + 1, END + 1), mask)
        for frame in range(BRANCH + 1, BRANCH + 1 + hold):
            pads[frame] = ".......A"
        pads[BRANCH + 1] = direction[:-2] + ("B" if b else ".") + "A"
        trials.append(dict(id=f"{label}b{b}-h{hold}-{tail}", edits=list(edits_for(pads))))
    collision = {**PLAY, "0x0784": {"min": 1, "max": 16}, "0x00ce": {"min": 18, "max": 35}}
    inside = {**PLAY, "0x00ce": 32, "0x001d": 0, "0x0086": {"min": 116, "max": 140}}
    return dict(
        schema_version=2, branch_frame=BRANCH, end_frame=END, trials=trials,
        milestones=[dict(id=key, kind="diagnostic", start_frame=BRANCH + 1, end_frame=END, when=value)
                    for key, value in (("ceiling_bump", collision), ("inside", inside))],
        trace_windows=[dict(start_frame=BRANCH + 1, end_frame=END)],
        references={}, continuations=[],
        limits=dict(max_episodes=len(trials) + 1,
                    max_emulated_frames=BRANCH + (len(trials) + 2) * (END - BRANCH)),
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--seed", choices=SEEDS, required=True)
    seed = parser.parse_args().seed
    name, expected = SEEDS[seed]
    movie = OUT / "support-001/candidates" / f"{name}.fm2"
    assert digest(movie) == expected
    run(f"hop-{seed}", movie, plan())


if __name__ == "__main__":
    main()
