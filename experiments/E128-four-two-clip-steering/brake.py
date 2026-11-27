#!/usr/bin/env python3
"""Move the braking earlier in the stock NES World 4-2 clip jump."""

import argparse
from itertools import product
import json
import subprocess
import sys

from steer import MOVIE, MOVIE_SHA, OUT, ROOM, ROOT, digest


BRANCH, END = 6772, 6820
B, LB, RB = "......B.", ".L....B.", "R.....B."
HOLDS = range(11, 15)


def config(hold):
    distinct = {}
    for delay, before, brake, coast in product(range(4), (B, RB), range(6, 10), (0, *range(6778, 6789))):
        pads = dict.fromkeys(range(BRANCH + 1, 6790), RB)
        start = BRANCH + 1 + delay
        pads.update(dict.fromkeys(range(BRANCH + 1, start), before))
        pads.update(dict.fromkeys(range(start, start + brake), LB))
        if coast:
            pads[coast] = B
        for frame in range(BRANCH + 1, BRANCH + 1 + hold):
            pads[frame] = pads[frame][:-1] + "A"
        lead = "run" if before == RB else "neutral"
        name = f"d{delay}-{lead}-b{brake}-c{coast}"
        distinct.setdefault(tuple(pads.items()), name)
    trials = [dict(id=name, edits=[dict(frame=f, length=1, buttons=mask) for f, mask in pads])
              for pads, name in distinct.items()]
    events = (("side-stop", 6784, 6793, {**ROOM, "0x0057": 0, "0x0785": 16}),
              ("clip-floor", 6793, 6802, {**ROOM, "0x001d": 0, "0x00ce": 128}),
              ("upper-floor", 6812, END, {**ROOM, "0x001d": 0, "0x00ce": 112,
                                          "0x0057": {"min": 20, "max": 40}}))
    return dict(schema_version=2, branch_frame=BRANCH, end_frame=END, trials=trials,
                milestones=[dict(id=name, kind="diagnostic", start_frame=first, end_frame=last, when=when)
                            for name, first, last, when in events], references={}, continuations=[],
                trace_windows=[dict(start_frame=lo, end_frame=hi)
                               for lo, hi in ((6784, 6792), (6795, 6800), (6812, 6818))],
                limits=dict(max_episodes=len(trials) + 1,
                            max_emulated_frames=BRANCH + (len(trials) + 2) * (END - BRANCH)))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("hold", type=int, choices=HOLDS)
    args = parser.parse_args()
    assert digest(MOVIE) == MOVIE_SHA
    job = config(args.hold)
    path = OUT / f"brake-{args.hold}.json"
    with path.open("x") as stream:
        json.dump(job, stream, indent=2)
        stream.write("\n")
    subprocess.run([sys.executable, "scripts/try_inputs_v2.py", "--movie", str(MOVIE), "--config", str(path),
                    "--out", str(OUT / f"brake-{args.hold}-001"), "--timeout", "180"], cwd=ROOT, check=True)


if __name__ == "__main__":
    main()
