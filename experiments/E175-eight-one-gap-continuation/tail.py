#!/usr/bin/env python3
"""Extend the verified 8-1 gap repair past the following Koopa."""

from hashlib import sha256
from itertools import product
import json
from pathlib import Path

from scout import END, GAMEPLAY, JUMP, OUT, RUN, spans, window


BRANCH = 8247
PARENT = Path(__file__).with_name("candidates") / "running-gap.fm2"
PARENT_SHA = "057f65d8daf43472815f04762708cd54a8f3099895f37e249bda2bab683e31ae"


def config():
    movie = PARENT.read_bytes()
    assert sha256(movie).hexdigest() == PARENT_SHA
    pads = [line.split(b"|")[2].decode() for line in movie.splitlines() if line.startswith(b"|")]
    jump_choices = [(0, 0), *product(range(8295, 8302), (1, 2, 4))]
    trials = []
    seen = set()
    for preparation, (launch, hold) in product((8248, 8257, 0), jump_choices):
        if preparation:
            replacements = dict.fromkeys(range(preparation, 8298 if not launch else 8294), RUN)
        else:
            replacements = {frame: RUN for frame in range(8248, 8298 if not launch else 8294)
                            if pads[frame - 1] == "R......."}
        if launch:
            replacements.update(dict.fromkeys(range(8294, 8305), RUN))
            replacements.update(dict.fromkeys(range(launch, launch + hold), JUMP))
        edits = tuple(sorted((frame, pad) for frame, pad in replacements.items() if pad != pads[frame - 1]))
        if edits and edits not in seen:
            seen.add(edits)
            trials.append(dict(id=f"p{preparation}-j{launch}-a{hold}", edits=list(spans(dict(edits)))))

    milestones = [
        dict(id="koopa-cleared", kind="diagnostic", **window(8314, 8508),
             when={**GAMEPLAY, "0x075c": 0, "0x006d": 3, "0x0086": {"min": 198, "max": 255},
                   "0x00ce": {"min": 1, "max": 176}}),
        dict(id="eight-two-ready", kind="section", **window(10500, END),
             when={**GAMEPLAY, "0x075c": 1, "0x074e": 1, "0x0750": 50, "0x0751": 2}),
    ]
    return dict(schema_version=2, branch_frame=BRANCH, end_frame=END, trials=trials,
                milestones=milestones, references={}, continuations=[],
                trace_windows=[window(8277, 8286), window(8294, 8304), window(8314, 8330)],
                limits=dict(max_episodes=len(trials) + 1,
                            max_emulated_frames=BRANCH + (len(trials) + 2) * (END - BRANCH)))


if __name__ == "__main__":
    path = OUT / "tail.json"
    with path.open("x") as file:
        file.write(json.dumps(config(), indent=2) + "\n")
