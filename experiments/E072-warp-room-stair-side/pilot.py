#!/usr/bin/env python3
"""Generate a bounded stair-side passage test for the original 4-2 warp room."""
import argparse
from itertools import product
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
OUT = ROOT / "local/experiments/E072/generated/stair-side.json"
MOVIE = ROOT / "experiments/E017-acceleration-physics/camera/candidates/coast-nine-frame-retimed.fm2"
BRANCH, END = 7526, 7580
RUN, JUMP, LEFT, BOTH = "R.....B.", "R.....BA", ".L....B.", "RL....B."
ANCHORS = list(product((7527, 7528, 7530, 7532), (1, 3, 5, 7, 10, 14)))
ACTIVE = {"0x075f": 3, "0x075c": 1, "0x0770": 1, "0x0772": 3, "0x074e": 1,
          "0x0750": 47, "0x0751": 0, "0x000e": 8, "0x00b5": 1}


def grouped(inputs):
    edits = []
    for frame, buttons in inputs.items():
        if not edits or edits[-1]["buttons"] != buttons:
            edits.append(dict(frame=frame, length=1, buttons=buttons))
        else:
            edits[-1]["length"] += 1
    return edits


def config():
    movie_rows = [row.split("|")[2] for row in MOVIE.read_text().splitlines() if row.startswith("|")]
    source_landing = {frame: movie_rows[frame - 1] for frame in range(7527, 7543)}
    profiles = {"no-jump": {}, "known-high-stair": source_landing}
    for takeoff, hold in ANCHORS:
        profiles[f"j{takeoff}-h{hold}"] = {frame: JUMP for frame in range(takeoff, takeoff + hold)}

    maneuvers = {"direct": {}}
    for frame, (mask, span) in product((7542, 7545, 7548, 7551, 7554),
                                       ((LEFT, 2), (LEFT, 6), (LEFT, 12), (BOTH, 6))):
        name = "left" if mask == LEFT else "both"
        maneuvers[f"{name}{frame}-h{span}"] = {update: mask for update in range(frame, frame + span)}
    for frame in (7549, 7552, 7555):
        maneuvers[f"lip-jump{frame}"] = {frame: JUMP}

    trials = []
    for (profile, approach), (maneuver, moves) in product(profiles.items(), maneuvers.items()):
        inputs = dict.fromkeys(range(BRANCH + 1, END + 1), RUN)
        inputs.update(approach)
        inputs.update(moves)
        trials.append(dict(id=f"{profile}-{maneuver}", edits=grouped(inputs)))
    assert len(trials) == 624
    events = [
        dict(id="stair_top_support", kind="diagnostic", start_frame=7536, end_frame=7564,
             when={**ACTIVE, "0x006d": 2, "0x0086": {"min": 220, "max": 240},
                   "0x00ce": 48, "0x001d": 0}),
        dict(id="side_contact", kind="diagnostic", start_frame=7540, end_frame=7570,
             when={**ACTIVE, "0x006d": 2, "0x0086": {"min": 225, "max": 255},
                   "0x00ce": {"min": 40, "max": 113}, "0x0785": 16}),
        dict(id="under_roof", kind="diagnostic", start_frame=7544, end_frame=END,
             when={**ACTIVE, "0x006d": 3, "0x0086": {"min": 16, "max": 70},
                   "0x00ce": {"min": 64, "max": 176}}),
    ]
    return dict(schema_version=3, branch_frame=BRANCH, end_frame=END, trials=trials,
                milestones=events, references={}, continuations=[],
                trace_windows=[dict(start_frame=7542, end_frame=7558)],
                limits=dict(max_episodes=len(trials) + 1,
                            max_emulated_frames=BRANCH + (len(trials) + 2) * (END - BRANCH)),
                event_context=dict(before_frames=2, after_frames=2, first_failure=True,
                                   milestones=[event["id"] for event in events],
                                   max_snapshots=(len(trials) + 1) * 20))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    content = json.dumps(config(), indent=2) + "\n"
    if args.check:
        assert OUT.read_text() == content
    else:
        OUT.parent.mkdir(exist_ok=True, parents=True)
        with OUT.open("x") as stream:
            stream.write(content)
    print("624 fixed stair-side histories")
