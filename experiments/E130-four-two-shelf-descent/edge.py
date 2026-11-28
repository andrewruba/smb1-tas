#!/usr/bin/env python3
"""Test lower-floor approaches to the second floating strip in World 4-2."""

import argparse
from itertools import groupby, product
import json
import subprocess
import sys

from scout import HERE, LB, OUT, RB, ROOM, ROOT, digest


MOVIE = HERE / "candidates/fast-descent.fm2"
MOVIE_SHA = "fd9ade2042b3dfac28a0e0df5a33a52f935c3291e4c2d1887a8e5ec1e414df16"
BRANCH, END = 6921, 6951
LAUNCHES = range(6922, 6926)
B = "......B."


def config(launch):
    prep_masks = (RB,) if launch == BRANCH + 1 else (RB, LB)
    histories = {}
    for prep, hold, coast, brake in product(prep_masks, range(10, 14), range(17), (-1, 0, 2, 4, 6, 8)):
        pads = dict.fromkeys(range(BRANCH + 1, END + 1), RB)
        if prep == LB:
            pads[launch - 1] = LB
        pads.update(dict.fromkeys(range(launch + 2, launch + 2 + coast), B))
        if brake >= 0:
            pads[launch + brake] = LB
        for frame in range(launch, launch + hold):
            pads[frame] = pads[frame][:-1] + "A"
        prep_name = "face-left" if prep == LB else "run"
        brake_name = "none" if brake < 0 else str(brake)
        label = f"{prep_name}-h{hold}-coast{coast}-brake{brake_name}"
        histories.setdefault(tuple(pads.values()), label)

    trials = []
    for pads, label in histories.items():
        frame, edits = BRANCH + 1, []
        for buttons, group in groupby(pads):
            length = sum(1 for _ in group)
            edits.append(dict(frame=frame, length=length, buttons=buttons))
            frame += length
        trials.append(dict(id=label, edits=edits))
    gates = (("brick-stop", 6934, 6948, {**ROOM, "0x0057": 0, "0x0785": 16}),
             ("upper-support", 6934, END, {**ROOM, "0x001d": 0, "0x00ce": 112}),
             ("live-end", END, END, ROOM))
    return dict(schema_version=2, branch_frame=BRANCH, end_frame=END, trials=trials,
                references={}, continuations=[],
                milestones=[dict(id=name, kind="diagnostic", start_frame=first, end_frame=last, when=when)
                            for name, first, last, when in gates],
                trace_windows=[dict(start_frame=BRANCH, end_frame=BRANCH), dict(start_frame=6934, end_frame=END)],
                limits=dict(max_episodes=len(trials) + 1,
                            max_emulated_frames=BRANCH + (len(trials) + 2) * (END - BRANCH)))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("launch", type=int, choices=LAUNCHES)
    args = parser.parse_args()
    assert digest(MOVIE) == MOVIE_SHA
    label = f"edge-{args.launch}"
    path = OUT / f"{label}.json"
    with path.open("x") as stream:
        json.dump(config(args.launch), stream, indent=2)
        stream.write("\n")
    subprocess.run([sys.executable, "scripts/try_inputs_v2.py", "--movie", str(MOVIE),
                    "--config", str(path), "--out", str(OUT / f"{label}-001"), "--timeout", "180"],
                   cwd=ROOT, check=True)


if __name__ == "__main__":
    main()
