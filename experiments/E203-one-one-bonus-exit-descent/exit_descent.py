#!/usr/bin/env python3
"""Generate NES controller inputs for the final World 1-1 bonus-room jump."""

from hashlib import sha256
from itertools import groupby, product
import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "local/experiments/E203"
PARENT = ROOT / "experiments/E158-one-one-running-shelf/candidates/short-middle-hop.fm2"
PARENT_HASH = "3e4f22cbc4a8c9daa133724fd00ff48642da47fca604550dff92ce8a941e08b8"
BRANCH, END = 730, 780
RUN, LEFT, NEUTRAL = "R.....B.", ".L......", "........"
STEERING = ("run", "coast", "legacy", "749", "751", "753", "755", "757")
BONUS = {"0x075f":0,"0x075c":0,"0x0770":1,"0x0772":3,"0x074e":2,"0x0750":165,"0x0751":10}


def pads(parent, launch, hold, steering):
    for frame in range(BRANCH+1,END+1):
        if steering=="legacy":
            direction=parent[frame-1]
        elif frame<launch or steering=="run":
            direction=RUN
        elif steering!="coast" and frame>=int(steering):
            direction=LEFT
        else:
            direction=NEUTRAL
        yield direction[:-1]+("A" if launch<=frame<launch+hold else ".")


def edits(sequence):
    frame=BRANCH+1
    for buttons,block in groupby(sequence):
        length=sum(1 for _ in block)
        yield dict(frame=frame,length=length,buttons=buttons)
        frame+=length


def event(name,first,last,when):
    return dict(id=name,kind="diagnostic",start_frame=first,end_frame=last,when=when)


def config(parent):
    variants=[dict(id="run-off",edits=[dict(frame=BRANCH+1,length=END-BRANCH,buttons=RUN)])]
    for launch,hold,steering in product(range(731,740),range(1,13),STEERING):
        if (launch,hold,steering)==(732,2,"legacy"):
            continue
        variants.append(dict(id=f"j{launch}-a{hold}-{steering}",edits=list(edits(pads(parent,launch,hold,steering)))))
    assert len(variants)==864
    playing={**BONUS,"0x000e":8,"0x00b5":1,"0x006d":0}
    milestones=[
        event("lip-descent",749,762,{**playing,"0x0086":{"min":173,"max":210},
                                    "0x00ce":{"min":126,"max":136},"0x009f":{"min":1,"max":5}}),
        event("exit-floor",760,775,{**playing,"0x0086":{"min":195,"max":223},"0x00ce":176,"0x001d":0}),
        event("side-pipe",760,END,{**BONUS,"0x000e":2,"0x00b5":1,"0x001d":0}),
    ]
    return dict(schema_version=2,branch_frame=BRANCH,end_frame=END,trials=variants,milestones=milestones,
                references={},continuations=[],trace_windows=[dict(start_frame=a,end_frame=b) for a,b in ((730,739),(747,767))],
                limits=dict(max_episodes=len(variants)+1,max_emulated_frames=BRANCH+(len(variants)+2)*(END-BRANCH)))


def main():
    raw=PARENT.read_bytes()
    assert sha256(raw).hexdigest()==PARENT_HASH
    masks=[row.split("|")[2].replace(" ",".") for row in raw.decode().splitlines() if row.startswith("|")]
    assert masks[731:733]==[".......A"]*2
    assert list(pads(masks,732,2,"legacy"))==masks[BRANCH:END]
    OUT.mkdir(parents=True,exist_ok=True)
    (OUT/"exit.json").write_text(json.dumps(config(masks),indent=2)+"\n")


if __name__ == "__main__":
    main()
