#!/usr/bin/env python3
"""Use stock controller inputs to retune two bounces before a World 8-1 pipe."""

from hashlib import sha256
from itertools import groupby, product
import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "local/experiments/E194"
PARENT = ROOT / "experiments/E190-eight-one-late-koopa/candidates/longer-route.fm2"
PARENT_SHA = "e5967eadacc31a537693e686a234adab1034d3b2403fa0e01dc1d6c908811722"
BRANCH, END = 8829, 8915
RUN = "R.....B."
LEVEL = {"0x075f": 7, "0x075c": 0, "0x0770": 1, "0x0772": 3, "0x000e": 8,
         "0x00b5": 1, "0x074e": 1}


def window(first, last):
    return dict(start_frame=first, end_frame=last)


def edits(pads, branch):
    frame = branch + 1
    for pad, group in groupby(pads):
        length = sum(1 for _ in group)
        yield dict(frame=frame, length=length, buttons=pad)
        frame += length


def config(branch, horizon, trials, milestones, trace_windows):
    return dict(schema_version=2, branch_frame=branch, end_frame=horizon, trials=trials,
                milestones=milestones, references={}, continuations=[], trace_windows=trace_windows,
                limits=dict(max_episodes=len(trials) + 1,
                            max_emulated_frames=branch + (len(trials) + 2) * (horizon - branch)))


def scout():
    movie = PARENT.read_bytes()
    assert sha256(movie).hexdigest() == PARENT_SHA
    source = [line.split(b"|")[2].decode() for line in movie.splitlines() if line.startswith(b"|")]
    trials = []
    for boost, release in product((0, *range(8830, 8837), 8877), range(8837, 8847)):
        pads = [(RUN if frame == boost else source[frame - 1])[:-1] + ("A" if frame < release else ".")
                for frame in range(BRANCH + 1, 8906)]
        trials.append(dict(id=f"b{boost}-a{release}", edits=list(edits(pads, BRANCH))))
    milestones = [
        dict(id="running-cap", kind="diagnostic", **window(8830, 8878), when={**LEVEL, "0x0057": 40}),
        dict(id="pipe-approach-floor", kind="diagnostic", **window(8882, 8912),
             when={**LEVEL, "0x001d": 0, "0x00ce": 176, "0x006d": 9, "0x0086": {"min": 65, "max": 129}}),
    ]
    return config(BRANCH, END, trials, milestones, [window(8882, 8913), window(END, END)])


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    with (OUT / "scout.json").open("x") as stream:
        stream.write(json.dumps(scout(), indent=2) + "\n")
