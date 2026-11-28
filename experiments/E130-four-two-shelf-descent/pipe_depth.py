#!/usr/bin/env python3
"""Retune the later five-update jump for a deeper X1152 foot contact."""

from itertools import product
import json
import subprocess
import sys

from pipe_contact import B, BRANCH, END, MOVIE, MOVIE_SHA, spans
from scout import LB, OUT, RB, ROOM, ROOT, digest


LAUNCH = 7044


def config():
    histories = {}
    for prep, first, length, coast, turn in product(range(1, 4), range(4), range(2, 7),
                                                     (0, 7050, 7051, 7052, 7053), (7056, 7057, 7058)):
        pads = dict.fromkeys(range(BRANCH + 1, END + 1), RB)
        pads.update(dict.fromkeys(range(LAUNCH - prep, LAUNCH), LB))
        pads.update(dict.fromkeys(range(LAUNCH + first, LAUNCH + first + length), LB))
        if coast:
            pads[coast] = B
        for frame in range(LAUNCH, LAUNCH + 5):
            pads[frame] = pads[frame][:-1] + "A"
        pads.update(dict.fromkeys(range(turn, turn + 2), LB))
        pads.update(dict.fromkeys(range(turn + 2, END + 1), B))
        name = f"p{prep}-l{first}h{length}-c{coast}-t{turn}"
        histories.setdefault(tuple(pads.items()), name)

    trials = [dict(id=name, edits=list(spans(dict(pads)))) for pads, name in histories.items()]
    pipe = {**ROOM, "0x006d": 4, "0x0086": {"min": 111, "max": 157}, "0x0750": 47, "0x0751": 0}
    gates = (("foot-stop", 7053, 7064, {**pipe, "0x00ce": {"min": 133, "max": 135},
                                        "0x0057": 0, "0x0785": 16}),
             ("interior", 7058, END, {**pipe, "0x00ce": 144, "0x001d": 0, "0x0490": 253, "0x0785": 16}))
    return dict(schema_version=2, branch_frame=BRANCH, end_frame=END, trials=trials, references={},
                continuations=[],
                milestones=[dict(id=name, kind="diagnostic", start_frame=first, end_frame=last, when=when)
                            for name, first, last, when in gates],
                trace_windows=[dict(start_frame=BRANCH, end_frame=BRANCH), dict(start_frame=7052, end_frame=END)],
                limits=dict(max_episodes=len(trials) + 1,
                            max_emulated_frames=BRANCH + (len(trials) + 2) * (END - BRANCH)))


def main():
    assert digest(MOVIE) == MOVIE_SHA
    path = OUT / "pipe-depth.json"
    with path.open("x") as stream:
        json.dump(config(), stream, indent=2)
        stream.write("\n")
    subprocess.run([sys.executable, "scripts/try_inputs_v2.py", "--movie", str(MOVIE),
                    "--config", str(path), "--out", str(OUT / "pipe-depth-001"), "--timeout", "180"], cwd=ROOT, check=True)


if __name__ == "__main__":
    main()
