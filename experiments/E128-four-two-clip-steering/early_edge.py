#!/usr/bin/env python3
"""Vary running force and inward recovery at the earlier World 4-2 contact."""

import argparse
from itertools import groupby, product
import json
import subprocess
import sys

from brake import B, LB, RB
from steer import HERE, OUT, ROOM, ROOT, digest


MOVIE = HERE / "candidates/earliest-lower-launch.fm2"
MOVIE_SHA = "807920f34f087d5f67971a04ed63a68d97855d583314b8765f16cbc62814bbe3"
BRANCH, END = 6923, 6978
LAUNCHES = (6924, 6925)
LRB = "RL....B."


def edits(pads):
    frame = BRANCH + 1
    for buttons, group in groupby(pads.values()):
        length = sum(1 for _ in group)
        yield dict(frame=frame, length=length, buttons=buttons)
        frame += length
    assert frame == END + 1


def config(launch):
    stop = launch + 16
    first_coast = launch if launch == BRANCH + 1 else launch + 2
    first_ground_pulse = launch + 36
    histories = []
    for coast, restart, pulse in product(range(stop - first_coast + 2), range(6, 10), (0, 2, 3, 4, 5)):
        pad = dict.fromkeys(range(BRANCH + 1, END + 1), RB)
        pad.update(dict.fromkeys(range(BRANCH + 1, launch), B))
        pad.update(dict.fromkeys(range(first_coast, first_coast + coast), B))
        pad[stop + 1] = LB
        pad.update(dict.fromkeys(range(stop + 2, stop + restart), B))
        pad.update(dict.fromkeys(range(first_ground_pulse, first_ground_pulse + pulse), LRB))
        for frame in range(launch, launch + 11):
            pad[frame] = pad[frame][:-1] + "A"
        histories.append(dict(id=f"coast-{coast}-restart-{restart}-pulse-{pulse}", edits=list(edits(pad))))

    gates = (("brick-stop", stop, stop + 1, {**ROOM, "0x0057": 0, "0x0785": 16}),
             ("lower-floor", launch + 33, launch + 39, {**ROOM, "0x001d": 0, "0x00ce": 176}),
             ("still-live", END, END, ROOM))
    return dict(schema_version=2, branch_frame=BRANCH, end_frame=END, trials=histories,
                references={}, continuations=[],
                milestones=[dict(id=name, kind="diagnostic", start_frame=first, end_frame=last, when=when)
                            for name, first, last, when in gates],
                trace_windows=[dict(start_frame=first, end_frame=last)
                               for first, last in ((stop, stop + 10), (launch + 33, launch + 44), (END, END))],
                limits=dict(max_episodes=len(histories) + 1,
                            max_emulated_frames=BRANCH + (len(histories) + 2) * (END - BRANCH)))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("launch", type=int, choices=LAUNCHES)
    args = parser.parse_args()
    assert digest(MOVIE) == MOVIE_SHA
    path = OUT / f"early-edge-{args.launch}.json"
    with path.open("x") as stream:
        json.dump(config(args.launch), stream, indent=2)
        stream.write("\n")
    subprocess.run([sys.executable, "scripts/try_inputs_v2.py", "--movie", str(MOVIE), "--config", str(path),
                    "--out", str(OUT / f"early-edge-{args.launch}-001"), "--timeout", "180"], cwd=ROOT, check=True)


if __name__ == "__main__":
    main()
