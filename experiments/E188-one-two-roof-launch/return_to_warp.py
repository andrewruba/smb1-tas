#!/usr/bin/env python3
"""Generate bounded World 1-2 pipe return inputs from real NES movie states."""

from hashlib import sha256
from itertools import product
import json

from launch import OUT, ROOM, RUN, RIGHT, LEFT_RUN, NEUTRAL, edits, event, window


END, EDIT_END = 4010, 3767
BOTH, DOWN, DOWN_FRAME = "RL......", "..D.....", 3758
RETURN_JUMPS = ((0,0), (3735,4), (3738,6), (3741,4))
SEEDS = {
    "run": ("j3662-a2-run", "a3d99140b7864e242dc44612623a0d0473a0cd47904ec1ae4ea1b16d04a1c0f7", 3700),
    "face": ("j3662-a2-face", "91ffd85c7c81a9070504c4a9ab1f9ac5e20f99a870d5862ab5b7a99e60b27cd6", 3700),
    "early": ("j3660-a5-trim", "c817ba5a790d45bee71d65b68eeade3982e44f436267dd70f96144ed08bcb83f", 3695),
}


def pads(seed, branch, turn, preparation, first_hold, dodge, return_jump):
    left_from = turn + preparation
    second, second_hold = return_jump
    for frame in range(branch + 1, EDIT_END + 1):
        if frame == DOWN_FRAME:
            yield DOWN
            continue
        if frame >= left_from:
            jump = frame < left_from + first_hold or second <= frame < second + second_hold
            yield LEFT_RUN[:-1] + ("A" if jump else ".")
        elif frame == turn:
            yield BOTH
        elif frame > turn:
            yield NEUTRAL
        elif frame <= branch + dodge:
            yield RIGHT[:-1] + "A"
        else:
            yield RUN if seed == "run" else NEUTRAL


def config(seed, branch):
    trials = []
    if seed == "early":
        timings = ((turn, preparation, 0, dodge)
                   for turn, preparation, dodge in product(range(3705,3713), (0,1), (1,3,5)))
    else:
        timings = ((turn, preparation, hold, 0)
                   for turn, preparation, hold in product(range(3703,3710), (0,1,2), (0,1,3,5)))
    for (turn, preparation, hold, dodge), joint in product(timings, RETURN_JUMPS):
        name = f"t{turn}-p{preparation}-a{hold}-d{dodge}-r{joint[0]}"
        trials.append(dict(id=name, edits=list(edits(branch+1,pads(seed,branch,turn,preparation,hold,dodge,joint)))))
    assert len(trials)==(192 if seed=="early" else 336)
    world_four={"0x075f":3,"0x075c":0,"0x0770":1,"0x0772":3}
    milestones = [
        event("warp-four", branch+1, 3745, {**ROOM,"0x06d6":4}),
        event("grounded-west", 3720, 3757, {**ROOM,"0x06d6":4,"0x001d":0,"0x00ce":128,"0x006d":11,
                                           "0x0057":{"min":216,"max":255}}),
        event("world-four-pipe", 3758, 3770,
              {**world_four,"0x000e":3,"0x074e":2,"0x0750":34,"0x0751":0}),
        event("world-four-playable", 3920, END,
              {**world_four,"0x000e":8,"0x074e":1,"0x0750":194,"0x0751":6},"section"),
    ]
    return dict(schema_version=2,branch_frame=branch,end_frame=END,trials=trials,milestones=milestones,
                references={},continuations=[],trace_windows=[window(branch,3719),window(3730,3744),window(3754,3761)],
                watches={"warp-control":"0x06d6"},
                limits=dict(max_episodes=len(trials)+1,max_emulated_frames=branch+(len(trials)+2)*(END-branch)))


def main():
    for seed,(name,digest,branch) in SEEDS.items():
        path=OUT/"launch-001/candidates"/f"{name}.fm2"
        assert sha256(path.read_bytes()).hexdigest()==digest
        (OUT/f"return-{seed}.json").write_text(json.dumps(config(seed,branch),indent=2)+"\n")


if __name__ == "__main__":
    main()
