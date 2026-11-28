#!/usr/bin/env python3
"""Test early above-plant and running under-plant departures from the X1152 pipe."""

import argparse
from itertools import product
import json
import subprocess
import sys

from pipe_contact import B, spans
from scout import HERE, OUT, RB, ROOM, ROOT, digest


MOVIE = HERE / "candidates/near-pipe-interior.fm2"
MOVIE_SHA = "fbd44c4926be0f3497dc798b1e8df58539d99300b80895aadaf2457832b5a8c1"
BRANCH, END = 7062, 7110
LRB = "RL....B."
KINDS = ("above", "running")


def choices_above():
    for jump, hold, prep, coast in product(range(7063, 7072), (1, 4, 8, 12, 16, 20, 26), (B, RB, LRB), (0, 1, 3, 5)):
        if jump == BRANCH + 1 and prep != B:
            continue
        pads = dict.fromkeys(range(BRANCH + 1, END + 1), B)
        pads.update(dict.fromkeys(range(jump + coast, END + 1), RB))
        if jump > BRANCH + 1:
            pads[jump - 1] = prep
        for frame in range(jump, jump + hold):
            pads[frame] = pads[frame][:-1] + "A"
        name = f"j{jump}-h{hold}-p{(B, RB, LRB).index(prep)}-c{coast}"
        yield name, pads


def choices_running():
    jumps = [(0, 0)] + list(product((6, 10, 14, 18, 22, 26), (6, 12, 18, 24, 30)))
    for start, style, (delay, hold) in product(range(7063, 7078, 2), (0, 1, 2), jumps):
        jump = start + delay
        if hold and jump > END:
            continue
        pads = dict.fromkeys(range(BRANCH + 1, END + 1), B)
        pads.update(dict.fromkeys(range(start, END + 1), RB))
        if style == 1:
            pads[start] = LRB
        if style == 2:
            pads.update(dict.fromkeys(range(start + 11, start + 15), LRB))
        for frame in range(jump, min(jump + hold, END + 1)):
            pads[frame] = pads[frame][:-1] + "A"
        yield f"r{start}-s{style}-d{delay}-h{hold}", pads


def config(kind):
    histories = {}
    for label, pads in choices_above() if kind == "above" else choices_running():
        histories.setdefault(tuple(pads.items()), label)
    trials = [dict(id=label, edits=list(spans(dict(pads)))) for pads, label in histories.items()]
    room = {**ROOM, "0x0750": 47, "0x0751": 0}
    gates = (("east-of-plant", 7070, 7101, {**room, "0x006d": 4, "0x0086": {"min": 148, "max": 210}}),
             ("left-block-floor", 7080, END, {**room, "0x00ce": 112, "0x001d": 0, "0x006d": 4,
                                               "0x0086": {"min": 180, "max": 228}}),
             ("live-end", END, END, room))
    return dict(schema_version=2, branch_frame=BRANCH, end_frame=END, trials=trials, references={},
                continuations=[],
                milestones=[dict(id=name, kind="diagnostic", start_frame=first, end_frame=last, when=when)
                            for name, first, last, when in gates],
                trace_windows=[dict(start_frame=first, end_frame=last) for first, last in
                               ((BRANCH, BRANCH), (7070, 7093), (7103, END))],
                limits=dict(max_episodes=len(trials) + 1,
                            max_emulated_frames=BRANCH + (len(trials) + 2) * (END - BRANCH)))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("kind", choices=KINDS)
    args = parser.parse_args()
    assert digest(MOVIE) == MOVIE_SHA
    label = f"pipe-exit-{args.kind}"
    path = OUT / f"{label}.json"
    with path.open("x") as stream:
        json.dump(config(args.kind), stream, indent=2)
        stream.write("\n")
    subprocess.run([sys.executable, "scripts/try_inputs_v2.py", "--movie", str(MOVIE),
                    "--config", str(path), "--out", str(OUT / f"{label}-001"), "--timeout", "180"], cwd=ROOT, check=True)


if __name__ == "__main__":
    main()
