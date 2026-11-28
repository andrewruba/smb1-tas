#!/usr/bin/env python3
"""Test recovery from selected earlier low contacts in stock World 4-2."""

import argparse
from itertools import groupby, product
import json
import subprocess
import sys

from edge import B, BRANCH, MOVIE, MOVIE_SHA, config as edge_config
from scout import LB, OUT, RB, ROOM, ROOT, digest


CONTACT, END = 6940, 6982
LRB = "RL....B."
PREFIXES = (
    ("coast4-brake6", 856.9375, 244), ("coast2-brake4", 856.9375, 132),
    ("coast6-brake8", 856.9375, 100), ("coast1-brake8", 856.9375, 76),
    ("coast0-brake2", 856.9375, 20), ("coast6-brakenone", 857.0, 244),
    ("coast15-brakenone", 857.0, 236), ("coast1-brakenone", 857.0, 220),
    ("coast10-brakenone", 857.0, 212), ("coast4-brake8", 856.875, 244),
    ("coast5-brake4", 856.8125, 244),
)
PULSES = ((0, 0), (6960, 3), (6960, 4), (6960, 5), (6961, 4))


def config(group):
    upstream = {trial["id"]: trial["edits"] for trial in edge_config(6924)["trials"]}
    histories = {}
    indices = range(5) if group == 0 else range(5, len(PREFIXES))
    for index, pulse, restart, board in product(indices, (0, *range(6942, 6949)),
                                                 range(6946, 6951), PULSES):
        if pulse >= restart:
            continue
        prefix, _, _ = PREFIXES[index]
        pads = dict.fromkeys(range(BRANCH + 1, END + 1), RB)
        for edit in upstream[f"face-left-h11-{prefix}"]:
            start = edit["frame"]
            stop = min(CONTACT + 1, start + edit["length"])
            pads.update(dict.fromkeys(range(start, stop), edit["buttons"]))
        pads[CONTACT + 1] = LB
        pads.update(dict.fromkeys(range(CONTACT + 2, restart), B))
        if pulse:
            pads[pulse] = RB
        start, length = board
        pads.update(dict.fromkeys(range(start, start + length), LRB))
        inventories = tuple(pads.values())
        label = f"prefix{index}-pulse{pulse}-restart{restart}-g{start}h{length}"
        histories.setdefault(inventories, label)

    trials = []
    for pads, label in histories.items():
        frame, edits = BRANCH + 1, []
        for buttons, group in groupby(pads):
            length = sum(1 for _ in group)
            edits.append(dict(frame=frame, length=length, buttons=buttons))
            frame += length
        trials.append(dict(id=label, edits=edits))
    gates = (("floor", 6954, 6970, {**ROOM, "0x001d": 0, "0x00ce": 176}),
             ("live-end", END, END, ROOM))
    return dict(schema_version=2, branch_frame=BRANCH, end_frame=END, trials=trials,
                references={}, continuations=[],
                milestones=[dict(id=name, kind="diagnostic", start_frame=first, end_frame=last, when=when)
                            for name, first, last, when in gates],
                trace_windows=[dict(start_frame=first, end_frame=last) for first, last in
                               ((CONTACT, 6950), (6959, 6965), (END, END))],
                limits=dict(max_episodes=len(trials) + 1,
                            max_emulated_frames=BRANCH + (len(trials) + 2) * (END - BRANCH)))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("group", type=int, choices=(0, 1))
    args = parser.parse_args()
    assert digest(MOVIE) == MOVIE_SHA
    label = f"recovery-{args.group}"
    path = OUT / f"{label}.json"
    with path.open("x") as stream:
        json.dump(config(args.group), stream, indent=2)
        stream.write("\n")
    subprocess.run([sys.executable, "scripts/try_inputs_v2.py", "--movie", str(MOVIE),
                    "--config", str(path), "--out", str(OUT / f"{label}-001"), "--timeout", "180"], cwd=ROOT, check=True)


if __name__ == "__main__":
    main()
