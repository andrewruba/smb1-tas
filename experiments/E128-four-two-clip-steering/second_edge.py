#!/usr/bin/env python3
"""Test controller approaches to the second floating brick strip in World 4-2."""

import argparse
from itertools import groupby, product
import json
import subprocess
import sys

from brake import B, LB, RB
from steer import HERE, OUT, ROOM, ROOT, digest


MOVIE = HERE / "candidates/lower-launch.fm2"
MOVIE_SHA = "fe800c589e96fca8a297bfdfacbc36fa9c338351d6a3da5a177739aee74b9b07"
BRANCH, LAUNCH, END = 6926, 6927, 6982
HOLDS = range(10, 14)


def edits(pads):
    frame = LAUNCH
    for buttons, group in groupby(pads):
        length = sum(1 for _ in group)
        yield dict(frame=frame, length=length, buttons=buttons)
        frame += length
    assert frame == END + 1


def config(hold):
    histories = {}
    for pre, brake, middle, coast in product(range(3), range(4, 9), range(3), (0, 14, 15, 16)):
        pads = [B] * pre + [LB] * brake + [B] * middle
        pads.extend([RB] * (END - BRANCH - len(pads)))
        if coast:
            pads[coast] = B
        for index in range(hold):
            pads[index] = pads[index][:-1] + "A"
        histories.setdefault(tuple(pads), f"n{pre}-l{brake}-n{middle}-c{coast}")

    trials = [dict(id=name, edits=list(edits(pads))) for pads, name in histories.items()]
    trials += [dict(id="run-under", edits=list(edits([RB] * (END - BRANCH)))),
               dict(id="run-jump", edits=list(edits([RB[:-1] + "A"] * hold + [RB] * (END - BRANCH - hold))))]
    events = (("brick-stop", 6935, 6960, {**ROOM, "0x0057": 0, "0x0785": 16}),
              ("brick-floor", 6940, 6970, {**ROOM, "0x001d": 0, "0x00ce": 112}),
              ("end-live", END, END, ROOM))
    return dict(schema_version=2, branch_frame=BRANCH, end_frame=END, trials=trials, references={},
                continuations=[],
                milestones=[dict(id=name, kind="diagnostic", start_frame=first, end_frame=last, when=when)
                            for name, first, last, when in events],
                trace_windows=[dict(start_frame=lo, end_frame=hi) for lo, hi in ((6938, 6959), (END, END))],
                limits=dict(max_episodes=len(trials) + 1,
                            max_emulated_frames=BRANCH + (len(trials) + 2) * (END - BRANCH)))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("hold", type=int, choices=HOLDS)
    args = parser.parse_args()
    assert digest(MOVIE) == MOVIE_SHA
    path = OUT / f"second-edge-{args.hold}.json"
    with path.open("x") as stream:
        json.dump(config(args.hold), stream, indent=2)
        stream.write("\n")
    subprocess.run([sys.executable, "scripts/try_inputs_v2.py", "--movie", str(MOVIE), "--config", str(path),
                    "--out", str(OUT / f"second-edge-{args.hold}-001"), "--timeout", "180"], cwd=ROOT, check=True)


if __name__ == "__main__":
    main()
