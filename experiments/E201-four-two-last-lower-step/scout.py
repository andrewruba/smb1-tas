#!/usr/bin/env python3
"""Compare the last lower-stair jump into the NES 4-2 warp-room wall."""

import argparse
from hashlib import file_digest
from itertools import groupby, product
import json
from pathlib import Path
import subprocess
import sys


ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "local/experiments/E201"
PARENT = ROOT / "experiments/E101-four-two-lower-stair-hop/candidates/lower-step.fm2"
PARENT_SHA = "f41f8917417f3651737a3d95828093b3cce4f7a996c7897861b730f5927ca4e2"
sys.path.insert(0, str(ROOT / "scripts"))
from try_inputs_v2 import h, validate_config  # noqa: E402

BRANCH, END = 7539, 7566
B, RB, LB, LR = "......B.", "R.....B.", ".L....B.", "RL....B."
ROOM = {"0x075f": 3, "0x075c": 1, "0x0770": 1, "0x0772": 3, "0x000e": 8,
        "0x074e": 1, "0x0750": 47, "0x0751": 0, "0x00b5": 1}


def milestone(name, first, last, fields):
    return dict(id=name, start_frame=first, end_frame=last, kind="diagnostic", when={**ROOM, **fields})


def comparison():
    early = ((0, 0), *product(range(7544, 7549), (0, 2, 4, 6)))
    late = ((0, 0), *product(range(7554, 7558), (1, 2)))
    trials = {}
    for launch, (pulse, coast), (turn, length) in product((RB, B), early, late):
        pads = dict.fromkeys(range(BRANCH + 1, END + 1), RB)
        pads[7541] = LR
        pads[7542] = launch[:-1] + "A"
        if pulse:
            pads[pulse] = LB
            pads.update(dict.fromkeys(range(pulse + 1, pulse + coast + 1), B))
        if turn:
            pads.update(dict.fromkeys(range(turn, turn + length), LB))
            pads.update(dict.fromkeys(range(turn + length, END + 1), B))
        frame, edits = BRANCH + 1, []
        for button, repeat in groupby(pads.values()):
            span = sum(1 for _ in repeat)
            edits.append(dict(frame=frame, length=span, buttons=button))
            frame += span
        label = f"a{int(launch == RB)}-l{pulse}c{coast}-t{turn}x{length}"
        trials.setdefault(tuple(pads.values()), dict(id=label, edits=edits))

    events = [
        milestone("low-support", 7541, 7541, {"0x00ce": 64, "0x001d": 0, "0x0057": 24, "0x0700": 24}),
        milestone("shallow-launch", 7542, 7542, {"0x00ce": 60, "0x001d": 1, "0x009f": 252}),
        milestone("inward-foot", 7548, 7562, {"0x00ce": {"min": 37, "max": 47}, "0x0045": 2,
                                               "0x0057": 0, "0x0490": 253, "0x0785": 16}),
        milestone("inner-probe", 7548, END, {"0x006d": 2, "0x0086": {"min": 254, "max": 255},
                                             "0x00ce": {"min": 37, "max": 63}}),
        milestone("step-support", 7548, END, {"0x006d": 2, "0x0086": {"min": 240, "max": 255},
                                              "0x00ce": 48, "0x001d": 0}),
        milestone("inside", 7548, END, {"0x006d": 3, "0x0086": {"min": 16, "max": 70},
                                        "0x00ce": {"min": 64, "max": 176}}),
    ]
    return dict(schema_version=2, branch_frame=BRANCH, end_frame=END, trials=list(trials.values()), milestones=events,
                references={}, continuations=[], trace_windows=[dict(start_frame=BRANCH, end_frame=END)],
                limits=dict(max_episodes=len(trials) + 1,
                            max_emulated_frames=BRANCH + (len(trials) + 2) * (END - BRANCH)))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    with PARENT.open("rb") as stream:
        assert file_digest(stream, "sha256").hexdigest() == PARENT_SHA
    config = comparison()
    if args.check:
        _, _, _, inputs = h.read_movie(PARENT)
        print(validate_config(config, inputs)["bounds"])
        return
    OUT.mkdir(parents=True, exist_ok=True)
    path = OUT / "scout.json"
    with path.open("x") as stream:
        json.dump(config, stream, indent=2)
        stream.write("\n")
    subprocess.run([sys.executable, "scripts/try_inputs_v2.py", "--movie", str(PARENT), "--config", str(path),
                    "--out", str(OUT / "scout-001"), "--timeout", "180"], cwd=ROOT, check=True)


if __name__ == "__main__":
    main()
