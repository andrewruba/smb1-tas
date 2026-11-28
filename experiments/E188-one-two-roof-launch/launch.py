#!/usr/bin/env python3
"""Generate NES inputs for the earlier launch from the World 1-2 low roof."""

import hashlib
from itertools import groupby, product
import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "local/experiments/E188"
PARENT = ROOT / "experiments/E184-one-two-entrance-acceleration/candidates/shifted-wall-approach.fm2"
PARENT_HASH = "347032bce74d9c59820aa8d1332983a485fe0f0317a82f7df27f1fc30f6c863c"
BRANCH, END = 3655, 3730
RUN, RIGHT, LEFT, LEFT_RUN, NEUTRAL = "R.....B.", "R.......", ".L......", ".L....B.", "........"
ROOM = {"0x075f": 0, "0x075c": 1, "0x0770": 1, "0x0772": 3, "0x000e": 8,
        "0x00b5": 1, "0x074e": 2}


def pads(first, hold, approach):
    for frame in range(BRANCH + 1, END + 1):
        jump = first <= frame < first + hold
        if approach in ("face", "trim") and frame == first - 1:
            mask = LEFT
        elif approach == "run" or frame < first:
            mask = RUN
        elif jump:
            mask = RIGHT
        elif approach == "trim" and 3679 <= frame <= 3680:
            mask = LEFT_RUN
        else:
            mask = NEUTRAL
        yield mask[:-1] + ("A" if jump else ".")


def edits(first, masks):
    for buttons, block in groupby(masks):
        length = sum(1 for _ in block)
        yield dict(frame=first, length=length, buttons=buttons)
        first += length


def window(start, end):
    return dict(start_frame=start, end_frame=end)


def event(name, first, last, when, kind="diagnostic"):
    return dict(id=name, kind=kind, **window(first, last), when=when)


def config():
    variants = [dict(id="run-off", edits=[dict(frame=BRANCH+1,length=END-BRANCH,buttons=RUN)])]
    for first,hold,approach in product(range(3657,3663),(1,2,3,4,5,6,8,12),("run","coast","face","trim")):
        name=f"j{first}-a{hold}-{approach}"
        variants.append(dict(id=name, edits=list(edits(BRANCH+1,pads(first,hold,approach)))))
    assert len(variants)==193
    support={**ROOM,"0x006d":11,"0x00ce":128,"0x001d":0}
    milestones = [
        event("world-four-top", 3670, 3720, {**support,"0x0086":{"min":20,"max":63}}),
        event("middle-top", 3670, 3720, {**support,"0x0086":{"min":84,"max":127}}),
        event("far-top", 3670, 3730, {**support,"0x0086":{"min":148,"max":191}}),
        event("warp-four", 3680, END, {**ROOM,"0x06d6":4}),
    ]
    return dict(schema_version=2,branch_frame=BRANCH,end_frame=END,trials=variants,milestones=milestones,
                references={},continuations=[],trace_windows=[window(BRANCH,3665),window(3678,3720)],
                watches={"warp-control":"0x06d6"},
                limits=dict(max_episodes=len(variants)+1,max_emulated_frames=BRANCH+(len(variants)+2)*(END-BRANCH)))


def main():
    assert hashlib.sha256(PARENT.read_bytes()).hexdigest()==PARENT_HASH
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT/"launch.json").write_text(json.dumps(config(),indent=2)+"\n")


if __name__ == "__main__":
    main()
