#!/usr/bin/env python3
"""Generate stock controller histories for the two World 8-1 pipes."""

from hashlib import sha256
from itertools import groupby, product
import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "local/experiments/E186"
PARENT = ROOT / "experiments/E175-eight-one-gap-continuation/candidates/next-koopa.fm2"
PARENT_SHA = "23029a63079a1f1a2a1f672be74b838afefa44c8a96193401e4264efdd69ef5b"
BRANCH, END = 8330, 8470
RUN = "R.....B."
WORLD_EIGHT = {"0x075f": 7, "0x0770": 1, "0x0772": 3, "0x000e": 8, "0x00b5": 1}
LEVEL = {**WORLD_EIGHT, "0x075c": 0, "0x074e": 1}


def window(first, last):
    return dict(start_frame=first, end_frame=last)


def edits(buttons, branch):
    frame = branch + 1
    for pad, group in groupby(buttons):
        length = sum(1 for _ in group)
        yield dict(frame=frame, length=length, buttons=pad)
        frame += length


def make_config(branch, end, trials, milestones, trace_windows):
    return dict(schema_version=2, branch_frame=branch, end_frame=end, trials=trials,
                milestones=milestones, references={}, continuations=[], trace_windows=trace_windows,
                limits=dict(max_episodes=len(trials) + 1,
                            max_emulated_frames=branch + (len(trials) + 2) * (end - branch)))


def config():
    movie = PARENT.read_bytes()
    assert sha256(movie).hexdigest() == PARENT_SHA
    source = [line.split(b"|")[2].decode() for line in movie.splitlines() if line.startswith(b"|")]
    histories = {}
    for prep, launch, hold, second in product((0, 8335, 8395), range(8396, 8406),
                                              (10, 12, 14, 16, 18), (0, 15, 17, 19, 21, 23)):
        if second and second <= hold:
            continue
        pad = [RUN[:-1] + source[frame - 1][-1] if frame <= prep else source[frame - 1]
               for frame in range(BRANCH + 1, 8396)]
        for frame in range(8396, 8455):
            a = launch <= frame < launch + hold or (second and launch + second <= frame < launch + second + 8)
            pad.append(RUN[:-1] + ("A" if a else "."))
        histories.setdefault(tuple(pad), f"p{prep}-j{launch}-a{hold}-s{second}")
    trials = [dict(id=label, edits=list(edits(pad, BRANCH))) for pad, label in histories.items()]
    milestones = [
        dict(id="low-pipe-support", kind="diagnostic", **window(8407, 8436),
             when={**LEVEL, "0x001d": 0, "0x006d": 4, "0x0086": {"min": 180, "max": 224}, "0x00ce": 112}),
        dict(id="running-after-pipes", kind="diagnostic", **window(8430, END),
             when={**LEVEL, "0x001d": 0, "0x006d": 5, "0x0086": {"min": 30, "max": 120},
                   "0x00ce": 128, "0x0057": 40}),
    ]
    trace_windows = [window(8395, 8405), window(8414, 8428), window(8458, 8458), window(END, END)]
    return make_config(BRANCH, END, trials, milestones, trace_windows)


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    with (OUT / "pipe.json").open("x") as stream:
        stream.write(json.dumps(config(), indent=2) + "\n")
