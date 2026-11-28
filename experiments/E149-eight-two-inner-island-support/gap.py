#!/usr/bin/env python3
"""Approach the last stock 8-2 stair from the verified island recovery."""

import argparse
from itertools import product
import json
import subprocess
import sys

from island import BUTTONS, OUT, ROOT, digest, edits, event


MOVIE = ROOT / "experiments/E149-eight-two-inner-island-support/candidates/inside-row.fm2"
MOVIE_SHA256 = "0e509a733015ebe4fcf057dd0d1c14cb4f69ef7b9f4feb401a7d97caa0f3429e"
BRANCH, END = 12338, 12390


def trial(name, prep, first, recover, coast):
    pads = []
    for frame in range(BRANCH + 1, END + 1):
        if frame == BRANCH + 1:
            movement = prep
        elif frame == first or not coast and first < frame < recover:
            movement = "lb"
        elif first < frame < recover:
            movement = "b"
        else:
            movement = "rb"
        pads.append(BUTTONS[movement])
    return dict(id=name, edits=edits(pads, BRANCH))


def config(coast):
    trials = [trial(f"{prep}-b{first}-r{recover}-c{int(coast)}", prep, first, recover, coast)
              for prep, first, recover in product(("rb", "lb", "lrb"), range(12340, 12354),
                                                    range(12355, 12375))]
    if not coast:
        trials.append(trial("run", "rb", 0, 0, False))
    events = [
        event("island-low-lip", 12350, END,
              {"0x001d": 0, "0x00ce": 192, "0x0086": {"min": 187, "max": 193}}),
        event("west-stair-contact", 12356, END,
              {"0x00ce": {"min": 185, "max": 196}, "0x0086": {"min": 209, "max": 216}}),
        event("stair-low-support", 12356, END,
              {"0x001d": 0, "0x00ce": 192, "0x0086": {"min": 212, "max": 250}}),
        event("stair-low-interior", 12356, END,
              {"0x001d": 0, "0x00ce": 192, "0x0086": {"min": 216, "max": 250}}),
    ]
    return dict(schema_version=2, branch_frame=BRANCH, end_frame=END, trials=trials,
                milestones=events, references={}, continuations=[],
                trace_windows=[dict(start_frame=12365, end_frame=12385)],
                limits=dict(max_episodes=len(trials) + 1,
                            max_emulated_frames=BRANCH + (len(trials) + 2) * (END - BRANCH)))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=("brake", "coast"))
    args = parser.parse_args()
    assert digest(MOVIE) == MOVIE_SHA256
    OUT.mkdir(parents=True, exist_ok=True)
    path = OUT / f"gap-{args.mode}.json"
    with path.open("x") as stream:
        json.dump(config(args.mode == "coast"), stream, indent=2)
        stream.write("\n")
    subprocess.run([sys.executable, "scripts/try_inputs_v2.py", "--movie", str(MOVIE),
                    "--config", str(path), "--out", str(OUT / f"gap-{args.mode}-001"), "--timeout", "240"],
                   cwd=ROOT, check=True)


if __name__ == "__main__":
    main()
