#!/usr/bin/env python3
"""Check a later low foot contact at the upper X800 strip in World 4-2."""

from itertools import product
import json
import subprocess
import sys

from pipe_contact import B, spans
from scout import EARLY_MOVIE, EARLY_SHA, LB, OUT, RB, ROOM, ROOT, digest


BRANCH, END = 6896, 6982
LRB = "RL....B."
APPROACH = "llnnrnrrrrrrrrrrr"
DIRECTIONS = {"l": LB, "n": B, "r": RB}


def config():
    trials = []
    for delay, phase, preload, pulse, bridge in product(range(5), range(4), (6922, 6923, 6924),
                                                        (0, 2, 3, 4, 5), (6944, 6945, 6946)):
        pads = dict.fromkeys(range(BRANCH + 1, END + 1), RB)
        pads[6898] = LB
        pads.update({frame: DIRECTIONS[key] for frame, key in enumerate(APPROACH, 6899)})
        pads.update(dict.fromkeys(range(6905, 6905 + delay), B))
        pads.update(dict.fromkeys(range(6913, 6913 + phase), B))
        for frame in range(6899, 6910):
            pads[frame] = pads[frame][:-1] + "A"
        pads[6916] = LB
        pads.update(dict.fromkeys(range(6917, 6924), B))
        pads[preload] = RB
        pads.update(dict.fromkeys(range(6935, 6935 + pulse), LRB))
        pads[bridge] = pads[bridge][:-1] + "A"
        name = f"d{delay}-f{phase}-r{preload}-g{pulse}-j{bridge}"
        trials.append(dict(id=name, edits=list(spans(pads))))
    gates = (("upper-stop", 6913, 6917, {**ROOM, "0x00ce": {"min": 53, "max": 55},
                                         "0x0057": 0, "0x0785": 16}),
             ("lower-strip", 6928, 6939, {**ROOM, "0x00ce": 112, "0x001d": 0}),
             ("next-strip", 6956, 6978, {**ROOM, "0x00ce": 112, "0x001d": 0, "0x006d": 3,
                                           "0x0086": {"min": 84, "max": 143}}),
             ("live-end", END, END, ROOM))
    return dict(schema_version=2, branch_frame=BRANCH, end_frame=END, trials=trials, references={},
                continuations=[],
                milestones=[dict(id=name, kind="diagnostic", start_frame=first, end_frame=last, when=when)
                            for name, first, last, when in gates],
                trace_windows=[dict(start_frame=lo, end_frame=hi) for lo, hi in
                               ((6897, 6899), (6911, 6926), (6933, 6940), (6962, 6965), (END, END))],
                limits=dict(max_episodes=len(trials) + 1,
                            max_emulated_frames=BRANCH + (len(trials) + 2) * (END - BRANCH)))


def main():
    assert digest(EARLY_MOVIE) == EARLY_SHA and len(APPROACH) == 17
    label = "later-upper"
    path = OUT / f"{label}.json"
    with path.open("x") as stream:
        json.dump(config(), stream, indent=2)
        stream.write("\n")
    subprocess.run([sys.executable, "scripts/try_inputs_v2.py", "--movie", str(EARLY_MOVIE),
                    "--config", str(path), "--out", str(OUT / f"{label}-001"), "--timeout", "180"], cwd=ROOT, check=True)


if __name__ == "__main__":
    main()
