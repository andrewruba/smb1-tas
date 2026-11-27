#!/usr/bin/env python3
"""Define controller-only opening acceleration checks for 8-3."""

import argparse
from hashlib import sha256
from itertools import product
import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
PARENT = ROOT / "movies/reference/happylee-smb-warps-1715M.fm2"
MOVIE_SHA = "66f28af696f95f642ae962829d51a4d7071ee3255cf39b277c84c6f3ff6e191b"
OUTPUT = ROOT / "local/experiments/E091/opening.json"
START, END = 13122, 13215
RIGHT, RUN, LEFT, BOTH, BOTH_B = "R.......", "R.....B.", ".L......", "RL......", "RL....B."
JUMP, NONE = ".......A", "........"
PLAYABLE = {"0x075f": 7, "0x075c": 2, "0x0770": 1, "0x0772": 3,
            "0x000e": 8, "0x0750": 33, "0x0751": 8, "0x00b5": 1}
PREPARATIONS = {
    "run": (RUN,),
    "run2": (RUN, RUN),
    "left": (LEFT,),
    "run-left": (RUN, LEFT),
    "coast-run-left": (NONE, RUN, LEFT),
}


def opening_schedules():
    for first, button in (("both", BOTH), ("both-b", BOTH_B)):
        for hold in range(1, 4):
            yield f"{first}-h{hold}", RIGHT, {13123: button, **{
                frame: RIGHT[:-1] + "A" for frame in range(13124, 13124 + hold)
            }}
    yield "ground", RUN, {}
    for frame in (13123, 13124):
        yield f"run-hop{frame}", RUN, {frame: RUN[:-1] + "A"}


def configuration(parent):
    trials = []
    seen = set()
    for (label, movement, first), prep_start, (name, preparation), release in product(
        opening_schedules(), range(13142, 13150), PREPARATIONS.items(), (13160, 13178)
    ):
        takeoff = prep_start + len(preparation)
        masks = dict.fromkeys(range(START + 1, prep_start), movement)
        masks.update(first)
        masks.update(zip(range(prep_start, takeoff), preparation, strict=True))
        right_end = max(13154, takeoff + 4)
        masks.update(dict.fromkeys(range(takeoff, right_end + 1), "R......A"))
        masks.update(dict.fromkeys(range(right_end + 1, release), JUMP))
        masks.update(dict.fromkeys(range(release, 13204), NONE))
        changes = tuple((frame, mask) for frame, mask in sorted(masks.items())
                        if mask != parent[frame - 1])
        if changes in seen:
            continue
        seen.add(changes)
        edits = [dict(frame=frame, length=1, buttons=mask) for frame, mask in changes]
        trials.append(dict(id=f"{label}-{prep_start}-{name}-release{release}", edits=edits))
    assert len(trials) == 636
    assert all(trial["edits"] for trial in trials)
    milestones = [
        dict(id="full_speed", kind="diagnostic", start_frame=13123, end_frame=END,
             when={**PLAYABLE, "0x0057": 40}),
        dict(id="opening_exit", kind="diagnostic", start_frame=END, end_frame=END,
             when={**PLAYABLE, "0x0057": 40, "0x001d": 0, "0x00ce": 176}),
    ]
    return dict(schema_version=2, branch_frame=START, end_frame=END, trials=trials,
                milestones=milestones, references={}, continuations=[],
                limits=dict(max_episodes=len(trials) + 1,
                            max_emulated_frames=START + (len(trials) + 2) * (END - START)))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    raw = PARENT.read_bytes()
    assert sha256(raw).hexdigest() == MOVIE_SHA
    rows = [line.split("|")[2] for line in raw.decode().splitlines() if line.startswith("|")]
    config = configuration(rows)
    print(config["limits"])
    if not args.check:
        OUTPUT.parent.mkdir(parents=True, exist_ok=True)
        with OUTPUT.open("x") as stream:
            stream.write(json.dumps(config, indent=2) + "\n")


if __name__ == "__main__":
    main()
