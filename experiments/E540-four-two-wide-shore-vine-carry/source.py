#!/usr/bin/env python3
"""Compare ordered source feet from the original-start NES vine carry."""

import json
from pathlib import Path
import sys


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
OUT = ROOT / "local/experiments/E540"
FIRST, END = 7146, 7160

sys.path.insert(0, str(HERE.parent / "E450-four-two-plant-free-source-camera-hold"))
from contact import carry, foot_reach, recovery


def run():
    proof = carry.load(HERE / "evidence.json")["far"]["pinned"]
    movie = HERE / proof["movie"]
    rows, sha = carry.pin_samples(movie, OUT / "fceux-wide-source")
    assert (sha, carry.digest(movie)) == (proof["trace_sha256"], proof["movie_sha256"])
    assert all(not any(rows[f][address] for address in (0x3a1, 0x723, 0x785))
               for f in range(FIRST, END+1))
    tiles = recovery.terrain(rows[FIRST])
    assert all(recovery.terrain(rows[f]) == tiles for f in range(FIRST, END+1))
    resolve = recovery.collision_model(tiles)
    for f in range(FIRST+1, END+1):
        assert recovery.check_pair(rows[f-1], rows[f], resolve)[0] == 0
    recovery.FIRST, recovery.LAST, recovery.MAX_ADVANCES = FIRST, END, 9_000_000
    recovery.future_reach = foot_reach
    root = recovery.state(rows[FIRST])
    return dict(origin=root, matched_updates=END-FIRST, result=recovery.screen({root: "E540"}, resolve))


if __name__ == "__main__":
    print(json.dumps(run(), indent=2))
