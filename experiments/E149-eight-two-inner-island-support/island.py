#!/usr/bin/env python3
"""Check whether the west edge of the final stock 8-2 island can support Mario."""

from hashlib import file_digest
from itertools import groupby, product
import json
from pathlib import Path
import subprocess
import sys


ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "local/experiments/E149"
PARENT = ROOT / "experiments/E144-eight-two-falling-koopa-gap/candidates/second-stomp.fm2"
PARENT_SHA256 = "be21ab3fb6cfec53fd529872bf0f964ec816799424ec70d09d79c04888699df0"
BRANCH, END = 12309, 12329
BUTTONS = {"n": "........", "b": "......B.", "l": ".L......", "lb": ".L....B.",
           "r": "R.......", "rb": "R.....B.", "lr": "RL......", "lrb": "RL....B."}
AREA = {"0x075f": 7, "0x075c": 1, "0x0770": 1, "0x0772": 3,
        "0x074e": 1, "0x000e": 8, "0x00b5": 1, "0x006d": 12}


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
    return dict(id=name, kind="diagnostic", start_frame=first, end_frame=last, when={**AREA, **when})


def config():
    trials = []
    for first, second, third in product(BUTTONS, BUTTONS, ("b", "rb")):
        pads = [BUTTONS[key] for key in (first, second, third)]
        pads.extend([BUTTONS["rb"]] * (END - BRANCH - len(pads)))
        trials.append(dict(id=f"{first}-{second}-{third}", edits=edits(pads, BRANCH)))
    events = [
        event("inside-support", 12312, END,
              {"0x001d": 0, "0x00ce": 112, "0x0086": {"min": 164, "max": 191}}),
        event("east-lower-lip", 12312, END,
              {"0x001d": 0, "0x00ce": 192, "0x0086": {"min": 190, "max": 211}}),
        event("lower-next-stair", 12312, END,
              {"0x001d": 0, "0x00ce": 192, "0x0086": {"min": 212, "max": 255}}),
    ]
    return dict(schema_version=2, branch_frame=BRANCH, end_frame=END, trials=trials,
                milestones=events, references={}, continuations=[],
                trace_windows=[dict(start_frame=BRANCH, end_frame=END)],
                limits=dict(max_episodes=len(trials) + 1,
                            max_emulated_frames=BRANCH + (len(trials) + 2) * (END - BRANCH)))


def main():
    assert digest(PARENT) == PARENT_SHA256
    OUT.mkdir(parents=True, exist_ok=True)
    path = OUT / "contact.json"
    with path.open("x") as stream:
        json.dump(config(), stream, indent=2)
        stream.write("\n")
    subprocess.run([sys.executable, "scripts/try_inputs_v2.py", "--movie", str(PARENT),
                    "--config", str(path), "--out", str(OUT / "contact-001"), "--timeout", "150"],
                   cwd=ROOT, check=True)


if __name__ == "__main__":
    main()
