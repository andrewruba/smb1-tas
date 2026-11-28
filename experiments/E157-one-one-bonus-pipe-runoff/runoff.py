#!/usr/bin/env python3
"""Vary the landing and run-off at the stock NES 1-1 bonus pipe."""

import argparse
from hashlib import file_digest
from itertools import groupby, product
import json
from pathlib import Path
import subprocess
import sys


ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "local/experiments/E157"
MOVIE = ROOT / "movies/reference/happylee-smb-warps-1715M.fm2"
SHA = "66f28af696f95f642ae962829d51a4d7071ee3255cf39b277c84c6f3ff6e191b"
BRANCH, END = 1048, 1088
N, R, RB, L, LB, LR, LRB = "........", "R.......", "R.....B.", ".L......", ".L....B.", "RL......", "RL....B."
ROOM = {"0x075f": 0, "0x075c": 0, "0x0770": 1, "0x0772": 3, "0x074e": 1,
        "0x006d": 10, "0x00b5": 1, "0x000e": 8}


def edits(pads):
    frame = BRANCH + 1
    for buttons, block in groupby(pads):
        length = sum(1 for _ in block)
        yield dict(frame=frame, length=length, buttons=buttons)
        frame += length


def event(name, first, when):
    return dict(id=name, kind="diagnostic", start_frame=first, end_frame=END, when={**ROOM, **when})


def hop_schedules(stock):
    schedules = {}
    for launch, (seed, prep), hold, facing in product(range(1049, 1056), enumerate((N, RB, L, LB, LR, LRB)),
                                                      range(4), range(1070, 1075)):
        pads = []
        for frame in range(BRANCH + 1, END + 1):
            if frame == launch - 1:
                buttons = prep
            elif frame == facing:
                buttons = L
            elif frame < launch or frame == facing - 1 or frame >= 1086:
                buttons = RB
            else:
                buttons = R
            if launch <= frame < launch + hold:
                buttons = buttons[:-1] + "A"
            pads.append(buttons)
        if pads != stock:
            schedules.setdefault(tuple(pads), f"j{launch}-p{seed}-a{hold}-l{facing}")
    compare = list(stock)
    for frame, pad in {1066: R, 1070: N, 1078: R, 1082: R, 1083: R}.items():
        compare[frame - BRANCH - 1] = pad
    schedules[tuple(compare)] = "e090-comparison"
    return schedules


def ground_schedules():
    schedules = {}
    pulses = ((0, 0), *product(range(1058, 1065), range(1, 5)))
    launches = (("run", RB), ("both", LR), ("both-b", LRB))
    for (name, launch), (first, length), turn in product(launches, pulses, (0, *range(1070, 1078))):
        pads = [launch] + [RB] * (END - BRANCH - 1)
        for frame in range(first, first + 2 * length, 2):
            pads[frame - BRANCH - 1] = LR
        if turn:
            pads[turn - BRANCH - 1] = L
        schedules.setdefault(tuple(pads), f"{name}-p{first}n{length}-l{turn}")
    return schedules


def config(schedules):
    trials = [dict(id=label, edits=list(edits(pads))) for pads, label in schedules.items()]
    assert len(trials) == len({trial["id"] for trial in trials})
    assert 0 < len(trials) <= 841
    events = [event("pipe-lip", 1050, {"0x00ce": 144, "0x001d": 0, "0x0086": {"min": 67, "max": 76}}),
              event("running", 1050, {"0x0057": 40}),
              event("running-floor", 1050, {"0x001d": 0, "0x00ce": 176, "0x0057": 40})]
    return dict(schema_version=2, branch_frame=BRANCH, end_frame=END, trials=trials, milestones=events,
                references={}, continuations=[], trace_windows=[dict(start_frame=BRANCH, end_frame=END)],
                limits=dict(max_episodes=len(trials) + 1,
                            max_emulated_frames=BRANCH + (len(trials) + 2) * (END - BRANCH)))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--ground", action="store_true")
    args = parser.parse_args()
    with MOVIE.open("rb") as stream:
        assert file_digest(stream, "sha256").hexdigest() == SHA
    pads = [line.split("|")[2] for line in MOVIE.read_text().splitlines() if line.startswith("|")]
    schedules = ground_schedules() if args.ground else hop_schedules(pads[BRANCH:END])
    label = "ground" if args.ground else "runoff"
    OUT.mkdir(parents=True, exist_ok=True)
    path = OUT / f"{label}.json"
    with path.open("x") as stream:
        json.dump(config(schedules), stream, indent=2)
        stream.write("\n")
    subprocess.run([sys.executable, "scripts/try_inputs_v2.py", "--movie", str(MOVIE),
                    "--config", str(path), "--out", str(OUT / f"{label}-001"), "--timeout", "180"],
                   cwd=ROOT, check=True)


if __name__ == "__main__":
    main()
