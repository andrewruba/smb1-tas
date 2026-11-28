#!/usr/bin/env python3
"""Generate stock NES return controls from the camera-close roof pose."""

from hashlib import sha256
from itertools import groupby, product
import json

from approach import BOTH, NEUTRAL, OUT, ROOM, ROOT, RUN


BRANCH, EDIT_END, END = 3667, 3767, 4010
PARENT = OUT / "clearance-001/candidates/transfer-e098-1.fm2"
PARENT_HASH = "e7508f42845682ea2e0dafeb5c8f17abd4927e4f82b36c102a63c77fe8af52a4"
CONTROL = ROOT / "experiments/E098-one-two-grounded-warp/candidates/grounded-return.fm2"
CONTROL_HASH = "3034ad7643d010ec768be46c59576c0323f6d01933e718a8e94603b9d5e4280b"
LEFT, LEFT_RUN, RIGHT_JUMP, RUN_JUMP, LEFT_JUMP, DOWN = (
    ".L......", ".L....B.", "R......A", "R.....BA", ".L....BA", "..D....."
)


def encode(masks):
    frame=BRANCH+1
    for buttons,block in groupby(masks):
        length=sum(1 for _ in block)
        yield dict(frame=frame,length=length,buttons=buttons)
        frame+=length


def return_inputs(launch,hold,approach,turn,second):
    for frame in range(BRANCH+1,EDIT_END+1):
        if frame==3758:
            yield DOWN
        elif frame==turn or (second and frame==turn+second):
            yield BOTH
        elif frame>turn:
            yield LEFT_JUMP if 3738<=frame<=3743 else LEFT_RUN
        elif approach=="face" and frame==launch-1:
            yield LEFT
        elif frame<launch:
            yield RUN
        elif frame<launch+hold:
            yield RUN_JUMP if approach=="run" else RIGHT_JUMP
        else:
            yield RUN if approach=="run" else NEUTRAL


def controls(movie,advance,hop):
    for frame in range(BRANCH+1,EDIT_END+1):
        if frame==3758:
            yield DOWN
        elif hop and 3738<=frame<=3743:
            yield LEFT_JUMP
        else:
            mask=movie[frame+advance-1]
            yield NEUTRAL if mask==DOWN else mask


def milestone(name,first,last,when,kind="diagnostic"):
    return dict(id=name,kind=kind,start_frame=first,end_frame=last,when=when)


def config(control):
    tests = [dict(id=f"j{launch}-a{hold}-{approach}-t{turn}-s{second}",
                  edits=list(encode(return_inputs(launch,hold,approach,turn,second))))
             for launch,hold,approach,turn,second in product((3669,3670,3671),(1,2,3,4,6,8),("run","face"),
                                                               range(3710,3717),(0,7,9))]
    for advance,hop in ((0,False),(1,False),(1,True)):
        tests.append(dict(id=f"e098-advance{advance}-hop{int(hop)}",edits=list(encode(controls(control,advance,hop)))))
    assert len(tests)==759
    world_four={"0x075f":3,"0x075c":0,"0x0770":1,"0x0772":3}
    middle={**ROOM,"0x006d":11,"0x0086":{"min":84,"max":124},"0x00ce":128,"0x001d":0}
    events=[
        milestone("middle-support",3692,3726,middle),
        milestone("warp-four",3695,3757,{**ROOM,"0x06d6":4}),
        milestone("grounded-warp",3695,3757,{**middle,"0x06d6":4}),
        milestone("grounded-west",3715,3757,{**middle,"0x06d6":4,"0x0057":{"min":216,"max":255}}),
        milestone("world-four-pipe",3758,3770,{**world_four,"0x000e":3,"0x074e":2,"0x0750":34,"0x0751":0}),
        milestone("world-four-playable",3920,END,{**world_four,"0x000e":8,"0x074e":1,"0x0750":194,"0x0751":6},"section"),
    ]
    return dict(schema_version=2,branch_frame=BRANCH,end_frame=END,trials=tests,milestones=events,
                references={},continuations=[],watches={"warp-control":"0x06d6"},
                trace_windows=[dict(start_frame=a,end_frame=b) for a,b in ((3667,3672),(3703,3726),(3735,3744),(3754,3762))],
                limits=dict(max_episodes=len(tests)+1,max_emulated_frames=BRANCH+(len(tests)+2)*(END-BRANCH)))


def main():
    assert sha256(PARENT.read_bytes()).hexdigest()==PARENT_HASH
    raw=CONTROL.read_bytes()
    assert sha256(raw).hexdigest()==CONTROL_HASH
    control=[row.split("|")[2].replace(" ",".") for row in raw.decode().splitlines() if row.startswith("|")]
    (OUT/"return.json").write_text(json.dumps(config(control),indent=2)+"\n")


if __name__ == "__main__":
    main()
