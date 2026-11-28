#!/usr/bin/env python3
"""Rank stock NES controller schedules for camera-close World 1-2 roof play."""

from collections import defaultdict
import csv
from hashlib import sha256
from itertools import groupby, product
import json
from pathlib import Path
import sys


ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/"experiments/E017-acceleration-physics/wall"))
from ground_model import FIELDS, step

OUT = ROOT / "local/experiments/E191"
PARENT = ROOT / "experiments/E184-one-two-entrance-acceleration/candidates/shifted-wall-approach.fm2"
PARENT_HASH = "347032bce74d9c59820aa8d1332983a485fe0f0317a82f7df27f1fc30f6c863c"
REFERENCE = ROOT / "local/experiments/E184/phase-wall-fceux-001/trace.csv"
BRANCH, PAUSE_END, END = 3585, 3599, 3684
CAMERA, TARGET = 2563, 2824 * 256
RUN, NEUTRAL, BOTH = "R.....B.", "........", "RL......"
ROOM = {"0x075f":0,"0x075c":1,"0x0770":1,"0x0772":3,"0x000e":8,"0x00b5":1,"0x074e":2}
ADDRESSES = {"speed":0x57,"force":0x705,"absolute":0x700,"facing":0x33,"moving":0x45,"running_speed":0x703,
             "running_timer":0x783,"friction_hi":0x701,"friction_lo":0x702,"max_right":0x456}


def movement(ram):
    state = {name:ram[addr] for name,addr in ADDRESSES.items()}
    state["x256"] = (ram[0x6d]*256+ram[0x86])*256+ram[0x400]
    state["speed"] = (state["speed"]+128)%256-128
    return state


def read_seed(movie):
    masks = [row.split("|")[2].replace(" ",".") for row in movie.decode().splitlines() if row.startswith("|")]
    with REFERENCE.open(newline="") as source:
        trace = {int(row["frame"]):bytes.fromhex(row["ram_hex"]) for row in csv.DictReader(source)
                 if BRANCH <= int(row["frame"]) <= 3608}
    seed = movement(trace[BRANCH])
    assert sha256(trace[BRANCH]).hexdigest()=="ee54e0ab1e47bd17542e18e9604c24bd73a9a3bc3c4ca7d6a61fbc76ac78c75c"
    state = seed
    for frame in range(BRANCH+1,3609):
        state = step(state,masks[frame-1])
        assert state == movement(trace[frame]), (frame,state,movement(trace[frame]))
    return seed


def prep_schedules():
    length=PAUSE_END-BRANCH
    yield from product((NEUTRAL,RUN),repeat=length)
    for hold in (1,2):
        for first in range(length-hold+1):
            for other in product((NEUTRAL,RUN),repeat=length-hold):
                yield other[:first]+(BOTH,)*hold+other[first:]


def prep_states(seed, minimum_speed=0):
    states = defaultdict(dict)
    trials = 0
    for masks in prep_schedules():
        trials += 1
        state = seed
        for pad in masks:
            state = step(state,pad)
            if state["speed"] < minimum_speed or state["x256"]//256-CAMERA > 129:
                break
        else:
            separation=state["x256"]//256-CAMERA
            if 123 <= separation <= 129:
                states[separation].setdefault(tuple(state[field] for field in FIELDS),(state,masks))
    assert trials==184320
    return states


def recover(state, profile):
    minimum, pulse = profile
    masks=[]
    sequence=[]
    arrival=None
    for frame in range(PAUSE_END+1,END+1):
        if not sequence and pulse and minimum<=state["speed"]<=22:
            sequence=[BOTH]*pulse+[RUN]
        mask=sequence.pop(0) if sequence else RUN
        masks.append(mask)
        state=step(state,mask)
        if state["speed"]==40 and state["x256"]>=TARGET and arrival is None:
            arrival=frame
    return arrival or END+1,state["x256"],tuple(masks)


def encode(masks):
    frame=BRANCH+1
    for buttons,block in groupby(masks):
        length=sum(1 for _ in block)
        yield dict(frame=frame,length=length,buttons=buttons)
        frame+=length


def definitions(seed, minimum_speed=0, nearest_separation=129):
    prep = prep_states(seed,minimum_speed)
    runs={(RUN,)*(END-BRANCH):"continuous-run"}
    report={}
    groups=((0,0),(11,1),(14,2))
    for separation,states in sorted(prep.items()):
        if separation > nearest_separation:
            continue
        report[str(separation)]=dict(states=len(states),profiles={})
        for profile in groups:
            ranks=[]
            for state,prefix in states.values():
                arrival,finish,tail=recover(state,profile)
                ranks.append((arrival,-finish,prefix,tail))
            leaders=sorted(ranks)[:8]
            report[str(separation)]["profiles"][str(profile[1])]=[arrival for arrival,_,_,_ in leaders]
            for rank,(_,_,prefix,tail) in enumerate(leaders,1):
                runs.setdefault(prefix+tail,f"sep{separation}-p{profile[1]}-r{rank}")
    return [dict(id=name,edits=list(encode(masks))) for masks,name in runs.items()],report


def make_config(trials):
    assert 1<=len(trials)<=169
    roof={**ROOM,"0x006d":11,"0x0086":{"min":8,"max":13},"0x00ce":64,"0x001d":0,"0x0057":40}
    return dict(schema_version=2,branch_frame=BRANCH,end_frame=END,trials=trials,
                milestones=[dict(id="roof",kind="diagnostic",start_frame=3655,end_frame=END,when=roof)],
                references={},continuations=[],
                trace_windows=[dict(start_frame=a,end_frame=b) for a,b in ((3585,3608),(3630,3636),(3655,3684))],
                limits=dict(max_episodes=len(trials)+1,max_emulated_frames=BRANCH+(len(trials)+2)*(END-BRANCH)))


def main():
    data=PARENT.read_bytes()
    assert sha256(data).hexdigest()==PARENT_HASH
    seed=read_seed(data)
    if sys.argv[1:] == ["--verify-prefix"]:
        print("Matched 23 grounded movement updates in the pinned NES replay.")
        return
    trials,report=definitions(seed)
    OUT.mkdir(parents=True,exist_ok=True)
    (OUT/"approach.json").write_text(json.dumps(make_config(trials),indent=2)+"\n")
    (OUT/"ranking.json").write_text(json.dumps(report,indent=2)+"\n")


if __name__=="__main__":
    main()
