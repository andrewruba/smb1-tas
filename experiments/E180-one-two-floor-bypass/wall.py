#!/usr/bin/env python3
"""Generate independent gameplay inputs for two World 1-2 pipe jumps."""

import hashlib
from itertools import product
import json

from carry import config as carry_config, edits, DOWN, NEUTRAL
from floor import OUT, RUN, window


BRANCH, EDIT_END, END = 3546, 3568, 4010
PARENT = OUT / "carry-ground-001/candidates/lift-2-wall0-down3766.fm2"
PARENT_HASH = "e7bd100464fb849c15c4873abf757677b217ea16e00726fed762b4bb1a190f1d"
LEFT, RIGHT = ".L......", "R......."


def pads(parent, first, second, hold, approach):
    for frame in range(BRANCH + 1, EDIT_END + 1):
        if approach == "run":
            mask = RUN
        elif approach == "left" and frame == first - 1:
            mask = LEFT
        elif frame <= 3554:
            mask = NEUTRAL
        elif frame <= 3566:
            mask = RIGHT
        else:
            mask = parent[frame - 1]
        jump = frame == first or second <= frame < second + hold
        yield mask[:-1] + ("A" if jump else ".")


def candidate(parent, first, second, hold, approach, down):
    changes = list(edits(BRANCH + 1, pads(parent, first, second, hold, approach)))
    if down != 3766:
        changes.extend([dict(frame=down, length=1, buttons=DOWN),
                        dict(frame=3766, length=1, buttons=NEUTRAL)])
    return dict(id=f"j{first}-k{second}-a{hold}-{approach}-d{down}", edits=changes)


def config(parent, restore=False):
    trials = [dict(id="replay-copy", edits=[])] if restore else [
        candidate(parent, first, second, hold, approach, down)
        for first, second, hold, approach, down in product(range(3548, 3552), range(3557, 3564),
                                                            (4, 5, 6), ("run", "neutral", "left"),
                                                            (3758, 3766))
    ]
    assert len(trials) == (1 if restore else 504)
    metadata = carry_config(parent)
    metadata.update(branch_frame=BRANCH,trials=trials,
                    trace_windows=[window(BRANCH, 3562), window(3570, 3595), window(3756, 3767)],
                    limits=dict(max_episodes=len(trials) + 1,
                                max_emulated_frames=BRANCH + (len(trials) + 2) * (END - BRANCH)))
    return metadata


def main():
    movie = PARENT.read_bytes()
    assert hashlib.sha256(movie).hexdigest() == PARENT_HASH
    parent = [line.split("|")[2].replace(" ", ".")
              for line in movie.decode().splitlines() if line.startswith("|")]
    assert parent[3765] == DOWN and parent[3757] == NEUTRAL
    (OUT / "wall.json").write_text(json.dumps(config(parent), indent=2) + "\n")
    (OUT / "wall-restore.json").write_text(json.dumps(config(parent, restore=True), indent=2) + "\n")


if __name__ == "__main__":
    main()
