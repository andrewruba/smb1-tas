#!/usr/bin/env python3
"""Generate stock NES controller inputs for the next 8-1 Koopa jump."""

import argparse
from hashlib import sha256
from itertools import groupby, product
import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "local/experiments/E190"
PARENT = ROOT / "experiments/E186-eight-one-pipe-continuation/candidates/far-floor.fm2"
PARENT_SHA = "fdc88a6a85ece0cee84685dfee818c19b778764be9cc690e24c5a5611460f5c4"
BRANCH, EDIT_END, END = 8689, 8710, 8900
RUN = "R.....B."
LEVEL = {"0x075f": 7, "0x075c": 0, "0x0770": 1, "0x0772": 3, "0x000e": 8,
         "0x00b5": 1, "0x074e": 1}


def window(first, last):
    return dict(start_frame=first, end_frame=last)


def edits(buttons, branch=BRANCH):
    frame = branch + 1
    for pad, group in groupby(buttons):
        length = sum(1 for _ in group)
        yield dict(frame=frame, length=length, buttons=pad)
        frame += length


def config():
    movie = PARENT.read_bytes()
    assert sha256(movie).hexdigest() == PARENT_SHA
    source = [line.split(b"|")[2].decode() for line in movie.splitlines() if line.startswith(b"|")]
    original = tuple(source[BRANCH:EDIT_END])
    histories = {}
    for launch, hold, prep in product(range(8691, 8700), range(1, 13), ("stock", "launch", "hold")):
        run_through = {"stock": BRANCH, "launch": launch, "hold": launch + hold - 1}[prep]
        pads = tuple((RUN if frame <= run_through else source[frame - 1])[:-1]
                     + ("A" if launch <= frame < launch + hold else ".")
                     for frame in range(BRANCH + 1, EDIT_END + 1))
        if pads != original:
            histories.setdefault(pads, f"j{launch}-a{hold}-{prep}")
    trials = [dict(id=label, edits=list(edits(pads))) for pads, label in histories.items()]
    events = [
        dict(id="bounce-near-koopa", kind="diagnostic", **window(8712, 8727),
             when={**LEVEL, "0x006d": 7, "0x0086": {"min": 154, "max": 190},
                   "0x00ce": {"min": 155, "max": 175}, "0x009f": 252}),
        dict(id="ground-after-koopa", kind="diagnostic", **window(8721, 8750),
             when={**LEVEL, "0x006d": 7, "0x0086": {"min": 207, "max": 255}, "0x001d": 0,
                   "0x00ce": 176, "0x0057": 40}),
        dict(id="same-pace-checkpoint", kind="diagnostic", **window(8900, 8900),
             when={**LEVEL, "0x006d": 9, "0x0086": {"min": 109, "max": 255}, "0x0057": 40}),
    ]
    return dict(schema_version=2, branch_frame=BRANCH, end_frame=END, trials=trials,
                milestones=events, references={}, continuations=[],
                trace_windows=[window(8694, 8697), window(8714, 8720), window(8733, 8736), window(END, END)],
                limits=dict(max_episodes=len(trials) + 1,
                            max_emulated_frames=BRANCH + (len(trials) + 2) * (END - BRANCH)))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--config", type=Path, default=OUT / "scout.json")
    args = parser.parse_args()
    OUT.mkdir(parents=True, exist_ok=True)
    with args.config.open("x") as stream:
        stream.write(json.dumps(config(), indent=2) + "\n")
