#!/usr/bin/env python3
"""Generate stock NES controller carries for the earlier World 1-2 start."""

import hashlib
from itertools import product
import json

from startup import OUT, PARENT as R000, PARENT_HASH as R000_HASH, ROOM, ROOT, window


BRANCH, END = 2664, 4010
PARENT = OUT / "startup-001/candidates/early-prep-424.fm2"
PARENT_HASH = "b9f89e45fdd1d4583f17a7c18214197fa1016402060dc52f81b045be80446b17"
E177 = ROOT / "experiments/E177-one-two-midcourse-jump/candidates"
E180 = ROOT / "experiments/E180-one-two-floor-bypass/candidates"
SUFFIXES = {
    "r000": (R000, R000_HASH),
    "low": (E177 / "low-running-arc.fm2", "d830c8b07f2e0073be1e6618b8f050fcc4bade567c8a96e38652060a3d08986d"),
    "floor": (E180 / "floor-bypass.fm2", "264a1e6f36f4406c2b7700bef6b9785f4da5a8c1f582469c3f1c8538b3c8171b"),
    "exit": (E180 / "early-exit-support.fm2", "e7bd100464fb849c15c4873abf757677b217ea16e00726fed762b4bb1a190f1d"),
}
RIGHT, RUN, DOWN, NEUTRAL = "R.......", "R.....B.", "..D.....", "........"


def movie_masks(path, sha256):
    data = path.read_bytes()
    assert hashlib.sha256(data).hexdigest() == sha256
    return [line.split("|")[2].replace(" ", ".")
            for line in data.decode().splitlines() if line.startswith("|")]


def variant(parent, suffix, payout, repair, down):
    changes = {frame: suffix[frame - 1] for frame in range(2691, END + 1)
               if suffix[frame - 1] != parent[frame - 1]}
    if repair == "run":
        changes[2672] = RUN
    else:
        count = int(repair)
        changes.update({frame: RIGHT for frame in range(2671 - count, 2671)})
    if down != 3766:
        changes.update({down: DOWN, 3766: NEUTRAL})
    return dict(id=f"{payout}-r{repair}-d{down}",
                edits=[dict(frame=f, length=1, buttons=changes[f]) for f in sorted(changes)])


def event(name, first, last, when, kind="diagnostic"):
    return dict(id=name, kind=kind, **window(first, last), when=when)


def config(parent, suffixes):
    trials = [variant(parent,suffix,payout,repair,down)
              for (payout,suffix),repair,down in product(suffixes.items(), ("5", "6", "run"), (3758, 3766))]
    assert len(trials) == 24
    playing_four = {"0x075f": 3, "0x075c": 0, "0x0770": 1, "0x0772": 3}
    run = {**ROOM, "0x0057": 40}
    events = [
        event("shelf-speed", 2672, 2672, {**run, "0x00ce": 128, "0x001d": 0}),
        event("floor-2050", 3300, 3335, {**run, "0x006d": 8, "0x0086": {"min": 2, "max": 255},
                                        "0x00ce": 176, "0x001d": 0}),
        event("exit-support", 3520, 3552, {**run, "0x006d": 10, "0x0086": {"min": 20, "max": 95},
                                         "0x00ce": 128, "0x001d": 0}),
        event("wall-2688", 3558, 3645, {**ROOM, "0x006d": 10, "0x0086": {"min": 128, "max": 255}}),
        event("world-four-pipe", 3748, 3880,
              {**playing_four, "0x000e": 3, "0x074e": 2, "0x0750": 34, "0x0751": 0}),
        event("world-four-playable", 3920, END,
              {**playing_four, "0x000e": 8, "0x074e": 1, "0x0750": 194, "0x0751": 6}, "section"),
    ]
    return dict(schema_version=2, branch_frame=BRANCH, end_frame=END, trials=trials, milestones=events,
                references={},continuations=[],
                trace_windows=[window(BRANCH,2690),window(2960,2986),window(3310,3324),window(3545,3553),
                               window(3570,3598),window(3757,3767)],
                watches={"warp-control":"0x06d6"},
                limits=dict(max_episodes=len(trials)+1,
                            max_emulated_frames=BRANCH+(len(trials)+2)*(END-BRANCH)))


def main():
    parent = movie_masks(PARENT, PARENT_HASH)
    suffixes = {name:movie_masks(*details) for name,details in SUFFIXES.items()}
    assert parent[2664:2670] == [NEUTRAL] * 6 and parent[2671] == ".L......"
    assert all(rows[3757] == NEUTRAL and rows[3765] == DOWN for rows in suffixes.values())
    (OUT / "carry.json").write_text(json.dumps(config(parent, suffixes), indent=2) + "\n")


if __name__ == "__main__":
    main()
