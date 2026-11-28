#!/usr/bin/env python3
"""Check a high-pipe-to-plant-pipe jump in the stock second 8-4 room."""

from hashlib import file_digest
from itertools import groupby, product
import json
from pathlib import Path
import subprocess
import sys


ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "local/experiments/E152"
MOVIE = ROOT / "experiments/E088-second-room-startup-force/candidates/early-next-pipe-takeoff.fm2"
MOVIE_SHA256 = "71f003ee94ee2e84b2fdafde9d17c977f282f258ef0ca1737dbfb9f7098092d7"
BRANCH, END = 15971, 16058
RB, LB, LRB, B = "R.....B.", ".L....B.", "RL....B.", "......B."
ROOM = {"0x075f": 7, "0x075c": 3, "0x0770": 1, "0x0772": 3, "0x074e": 3,
        "0x000e": 8, "0x00b5": 1, "0x0754": 1}


def digest(path):
    with path.open("rb") as stream:
        return file_digest(stream, "sha256").hexdigest()


def edits(pads, branch):
    frame = branch + 1
    spans = []
    for buttons, group in groupby(pads):
        count = sum(1 for _ in group)
        spans.append(dict(frame=frame, length=count, buttons=buttons))
        frame += count
    return spans


def event(name, first, last, when):
    return dict(id=name, kind="diagnostic", start_frame=first, end_frame=last, when={**ROOM, **when})


def config():
    trials = []
    for jump, hold, prep in product(range(15981, 15989), range(26, 35), (RB, LB, LRB, B)):
        pads = [RB] * (END - BRANCH)
        pads[jump - BRANCH - 2] = prep
        for frame in range(jump, jump + hold):
            pads[frame - BRANCH - 1] = RB[:-1] + "A"
        name = f"j{jump}-a{hold}-p{(RB, LB, LRB, B).index(prep)}"
        trials.append(dict(id=name, edits=edits(pads, BRANCH)))
    plant = {"0x006d": 8, "0x001d": 0, "0x00ce": 144}
    events = [
        event("plant-pipe-support", 16031, END, {**plant, "0x0086": {"min": 52, "max": 92}}),
        event("east-plant-support", 16039, END,
              {**plant, "0x0086": {"min": 80, "max": 92}, "0x0057": {"min": 25, "max": 40}}),
        event("survived", END, END, {"0x006d": 8}),
    ]
    windows = ((15981, 15990), (16015, 16015), (16039, 16054))
    return dict(schema_version=2, branch_frame=BRANCH, end_frame=END, trials=trials,
                milestones=events, references={}, continuations=[],
                trace_windows=[dict(start_frame=a, end_frame=b) for a, b in windows],
                limits=dict(max_episodes=len(trials) + 1,
                            max_emulated_frames=BRANCH + (len(trials) + 2) * (END - BRANCH)))


def main():
    assert digest(MOVIE) == MOVIE_SHA256
    OUT.mkdir(parents=True, exist_ok=True)
    path = OUT / "transfer.json"
    with path.open("x") as stream:
        json.dump(config(), stream, indent=2)
        stream.write("\n")
    subprocess.run([sys.executable, "scripts/try_inputs_v2.py", "--movie", str(MOVIE),
                    "--config", str(path), "--out", str(OUT / "transfer-001"), "--timeout", "200"],
                   cwd=ROOT, check=True)


if __name__ == "__main__":
    main()
