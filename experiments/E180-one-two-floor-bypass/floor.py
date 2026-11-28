#!/usr/bin/env python3
"""Generate NES controller movies for running below the World 1-2 shelves."""

import hashlib
from itertools import groupby, product
import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "local/experiments/E180"
PARENT = ROOT / "experiments/E177-one-two-midcourse-jump/candidates/low-running-arc.fm2"
PARENT_HASH = "d830c8b07f2e0073be1e6618b8f050fcc4bade567c8a96e38652060a3d08986d"
BRANCH, A_RESUME, EDIT_END, END = 3040, 3156, 3310, 3325
RUN, COAST = "R.....B.", "........"
ROOM = {"0x075f": 0, "0x075c": 1, "0x0770": 1, "0x0772": 3, "0x000e": 8,
        "0x00b5": 1, "0x074e": 2}


def pads(parent, launch, hold, shift, steering):
    for frame in range(BRANCH + 1, EDIT_END + 1):
        if steering in ("no-jump", "stock-a"):
            jump = steering == "stock-a" and parent[frame - 1][-1] == "A"
            direction = RUN
        elif frame < A_RESUME:
            jump = launch <= frame < launch + hold
            direction = COAST if frame >= launch and steering == "coast" else RUN
        else:
            jump = parent[frame - shift - 1][-1] == "A"
            direction = parent[frame - 1] if steering == "coast" else RUN
        yield direction[:-1] + ("A" if jump else ".")


def edits(sequence):
    frame = BRANCH + 1
    for buttons, block in groupby(sequence):
        length = sum(1 for _ in block)
        yield dict(frame=frame, length=length, buttons=buttons)
        frame += length


def window(start, end):
    return dict(start_frame=start, end_frame=end)


def event(name, start, end, x_page, x_low, height):
    return dict(id=name, kind="diagnostic", **window(start, end),
                when={**ROOM, "0x006d": x_page, "0x0086": x_low, "0x00ce": height,
                      "0x0057": 40, "0x001d": 0})


def config(parent):
    trials = [dict(id=f"floor-{steering}", edits=list(edits(pads(parent, 0, 0, 0, steering))))
              for steering in ("no-jump", "stock-a")]
    for launch, hold, shift, steering in product(range(3108, 3117), (20, 24, 28, 30, 34),
                                                 (-1, 0, 1), ("run", "coast")):
        name = f"j{launch}-a{hold}-shift{shift:+d}-{steering}".replace("+", "p")
        trials.append(dict(id=name, edits=list(edits(pads(parent, launch, hold, shift, steering)))))
    assert len(trials) == 272
    events = [event("floor-1530", 3106, 3120, 5, {"min": 250, "max": 255}, 176),
              event("first-pipe-top", 3150, 3165, 6, {"min": 100, "max": 136}, 128),
              event("floor-2030", 3305, END, 7, {"min": 238, "max": 255}, 176)]
    return dict(schema_version=2, branch_frame=BRANCH, end_frame=END, trials=trials,
                milestones=events, references={}, continuations=[],
                trace_windows=[window(3040, 3044), window(3108, 3116), window(3152, 3161),
                               window(3208, 3211), window(3309, 3316)],
                limits=dict(max_episodes=len(trials) + 1,
                            max_emulated_frames=BRANCH + (len(trials) + 2) * (END - BRANCH)))


def main():
    movie = PARENT.read_bytes()
    assert hashlib.sha256(movie).hexdigest() == PARENT_HASH
    parent = [line.split("|")[2].replace(" ", ".")
              for line in movie.decode().splitlines() if line.startswith("|")]
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "floor.json").write_text(json.dumps(config(parent), indent=2) + "\n")


if __name__ == "__main__":
    main()
