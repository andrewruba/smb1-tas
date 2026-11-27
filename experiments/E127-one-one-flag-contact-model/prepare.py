#!/usr/bin/env python3
"""Reproduce the two capped-air preparation tests before the 1-1 flag."""

import argparse
from itertools import product
import json
import subprocess
import sys

from screen import HERE, OUT, ROOT, digest


E116 = HERE.parent / "E116-one-one-early-floor-composition/candidates"
PARENTS = {
    "phase": ("early-floor", "8a742e194d72d25663e0f5d867af830fdf88b9bb2dcc0e35fb0a37f5dedc9e9c"),
    "faster": ("faster-approach", "322bd01dbb140a56a9a893e8f951e1bfc2947e84aff6172077bf234561e1030b"),
}
BRANCH, END = 1239, 1293
N, L, R, LR, RB = "........", ".L......", "R.......", "RL......", "R.....B."
ROOM = {"0x075f": 0, "0x075c": 0, "0x0770": 1, "0x0772": 3, "0x074e": 1,
        "0x0750": 194, "0x0751": 0, "0x00b5": 1}


def trial(name, pads):
    return dict(id=name, edits=[dict(frame=f, length=1, buttons=pad) for f, pad in sorted(pads.items())])


def config(family):
    trials = []
    tail = {1283: L, 1286: N, 1287: R}
    if family == "phase":
        for count, floor, left_jump in product(range(32), (True, False), (True, False)):
            pads = dict.fromkeys(range(1240, 1240 + count), RB)
            pads.update(tail)
            pads.update({1284: R if floor else N, 1285: ".L.....A" if left_jump else "......BA"})
            trials.append(trial(f"f{count}-floor{floor}-jump{left_jump}", pads))
    else:
        for index, (first, second, jump) in enumerate(product((N, L, R, LR), repeat=3)):
            pads = {1282: L, 1283: first, 1284: second, 1285: jump[:-1] + "A", 1286: N, 1287: R}
            trials.append(trial(f"avoid-second-{index:02d}", pads))
        for count, pairs, right in product(range(16), range(4, 8), (False, True)):
            pads = dict.fromkeys(range(1240, 1240 + count), RB)
            pads.update({f: L if f % 2 == 0 else R for f in range(1260, 1260 + pairs * 2)})
            pads.update({**tail, 1284: R if right else N, 1285: ".L.....A"})
            trials.append(trial(f"phase{count}-pairs{pairs}-right{right}", pads))
    events = (("early-floor", 1283, 1284, {**ROOM, "0x000e": 8, "0x001d": 0, "0x00ce": 176,
                                         "0x006d": 12, "0x0086": {"min": 75, "max": 94}}),
              ("low-direct", 1285, 1293, {**ROOM, "0x000e": 5, "0x001d": 3,
                                         "0x070f": {"min": 164, "max": 167}}))
    return dict(schema_version=2, branch_frame=BRANCH, end_frame=END, trials=trials,
                references={}, continuations=[], milestones=[dict(id=name, kind="diagnostic", start_frame=lo,
                                                                   end_frame=hi, when=when)
                                                              for name, lo, hi, when in events],
                trace_windows=[dict(start_frame=a, end_frame=b) for a, b in
                               ((1239, 1242), (1255, 1255), (1260, 1260), (1275, 1275), (1279, 1290))],
                limits=dict(max_episodes=len(trials) + 1,
                            max_emulated_frames=BRANCH + (len(trials) + 2) * (END - BRANCH)))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("family", choices=PARENTS)
    args = parser.parse_args()
    parent, checksum = PARENTS[args.family]
    movie = E116 / f"{parent}.fm2"
    assert digest(movie) == checksum
    path = OUT / f"repro-{args.family}.json"
    with path.open("x") as stream:
        json.dump(config(args.family), stream, indent=2)
        stream.write("\n")
    subprocess.run([sys.executable, "scripts/try_inputs_v2.py", "--movie", str(movie), "--config", str(path),
                    "--out", str(OUT / f"repro-{args.family}-001"), "--timeout", "180"], cwd=ROOT, check=True)


if __name__ == "__main__":
    main()
