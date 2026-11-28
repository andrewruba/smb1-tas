#!/usr/bin/env python3
"""Generate one-update-earlier World 1-2 wall and warp controller playback."""

from itertools import product
import json

from carry import DOWN, NEUTRAL, RUN, event, movie_masks
from startup import OUT, PARENT as R000, PARENT_HASH as R000_HASH, ROOM, ROOT, window


BRANCH, END = 3334, 4010
PARENT = OUT / "carry-001/candidates/exit-r6-d3766.fm2"
PARENT_HASH = "e071f3b14a4227d4cc976be8ac63b5535e6a16528bdd79d3895ed7a950d39c22"
E099 = ROOT / "experiments/E099-one-two-wall-contact-search/candidates/roof-approach.fm2"
E099_HASH = "b8e0beb68824851e27d72c53cdcb47982316cdf54be818ac75100392c33ccbb2"
COAST = {"none": (), "early": (3335, 3336), "late": (3507, 3508), "both": (3335, 3336, 3507, 3508)}


def variant(parent, suffix, route, phase, last, down):
    changes = {frame: "." + parent[frame - 1][1:] for frame in COAST[phase]}
    changes[3547] = RUN
    for frame in range(3548, 3767):
        mask = suffix[frame] if frame <= last else suffix[frame - 1]
        if mask == DOWN:
            mask = NEUTRAL
        if mask != parent[frame - 1]:
            changes[frame] = mask
    changes[down] = DOWN
    return dict(id=f"{route}-{phase}-to{last}-d{down}",
                edits=[dict(frame=f, length=1, buttons=changes[f]) for f in sorted(changes)])


def config(parent, suffixes):
    trials = [variant(parent,suffix,route,setup,last,down)
              for (route,suffix),setup,last,down in product(suffixes.items(), COAST, (3645,3766), (3758,3765,3766))]
    assert len(trials) == 48
    playing_four = {"0x075f": 3, "0x075c": 0, "0x0770": 1, "0x0772": 3}
    events = [
        event("entrance-match", 3547, 3547, {**ROOM, "0x006d": 10, "0x0086": 60, "0x0400": 128,
                                            "0x00ce": 128, "0x001d": 0, "0x0057": 40, "0x0705": 196,
                                            "0x071a": 9, "0x071c": 202}),
        event("wall-2688", 3558, 3645, {**ROOM, "0x006d": 10, "0x0086": {"min": 128, "max": 255}}),
        event("warp-four", 3680, 3770, {**ROOM, "0x06d6": 4}),
        event("world-four-pipe", 3748, 3880,
              {**playing_four, "0x000e": 3, "0x074e": 2, "0x0750": 34, "0x0751": 0}),
        event("world-four-playable", 3920, END,
              {**playing_four, "0x000e": 8, "0x074e": 1, "0x0750": 194, "0x0751": 6}, "section"),
    ]
    return dict(schema_version=2, branch_frame=BRANCH, end_frame=END, trials=trials, milestones=events,
                references={},continuations=[],
                trace_windows=[window(3334,3336),window(3490,3492),window(3506,3508),window(3545,3550),
                               window(3569,3596),window(3757,3767)],
                watches={"warp-control":"0x06d6"},
                limits=dict(max_episodes=len(trials)+1,
                            max_emulated_frames=BRANCH+(len(trials)+2)*(END-BRANCH)))


def main():
    parent = movie_masks(PARENT, PARENT_HASH)
    suffixes = {"stock":movie_masks(R000, R000_HASH), "roof":movie_masks(E099, E099_HASH)}
    assert all(parent[f - 1] == "R.....BA" for f in COAST["both"])
    assert all(rows[3765] == DOWN for rows in suffixes.values())
    (OUT / "phase.json").write_text(json.dumps(config(parent, suffixes), indent=2) + "\n")


if __name__ == "__main__":
    main()
