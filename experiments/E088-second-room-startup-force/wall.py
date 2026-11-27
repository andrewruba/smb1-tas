#!/usr/bin/env python3
"""Check actual pipe entries from the two measured 16131 supports."""
import argparse
from itertools import groupby, product
import json
import subprocess
import sys

from search import END, FISH, HARNESS, HERE, OUT, PARENT, PINS, PIPE, PLAY, ROOT, buttons, milestone, sha
from transfer import plan


BRANCH = 16131
SEEDS = {
    "early": (HERE / "candidates/one-hop-past-plant.fm2",
              "7578ab7bc7f9364ad18b0a426131657caeb5637d4d0a24c72144a4e5ddbe9897"),
    "e044": (ROOT / "experiments/E044-upstream-paratroopa/recovery/candidates/jump-16090-h6.fm2",
              "0b5ed75e1ef7592c3955883f1b06d2487a736ddc9fe693de20d264da10ffc538"),
}


def configuration(reference):
    trials = []
    approaches = [(16132, 130)] + list(product(range(16133, 16136), (130, 64)))
    for (jump, prep), hold, brake, wall in product(
            approaches, (21, 23, 25, 27, 29, 31), (0, *range(16155, 16159)),
            ("near", "long", "coast", "left")):
        pads = dict.fromkeys(range(BRANCH + 1, 16186), 0)
        for frame in range(BRANCH + 1, jump):
            pads[frame] = 130
        if jump > BRANCH + 1:
            pads[jump - 1] = prep
        for frame in range(jump, 16164):
            a = int(frame < jump + hold)
            lr = 128 if frame < jump + 11 else 0
            if frame == brake:
                lr = 64
            pads[frame] = lr | a
        for frame in range(16164, 16183):
            pads[frame] = reference[frame - 1][1]
        if wall == "long":
            for frame in range(16164, 16169):
                pads[frame] |= 1
        if wall == "coast":
            pads[16166] &= 3
        if wall == "left":
            pads[16164] |= 64
        for frame in range(16183, 16186):
            pads[frame] = 32
        edits = []
        for mask, group in groupby(pads, key=pads.__getitem__):
            frames = list(group)
            edits.append(dict(frame=frames[0], length=len(frames), buttons=buttons(mask)))
        trials.append(dict(id=f"j{jump}p{prep}h{hold}-b{brake}-{wall}", edits=edits))
    assert len(trials) == 840
    anchors = [
        milestone("wall_ground", 16160, 16164,
                  {**PLAY, "0x000e": 8, "0x001d": 0, "0x00ce": 96, "0x006d": 9,
                   "0x0086": {"min": 112, "max": 130}}),
        milestone("raised_pipe", 16175, 16185, PIPE),
        milestone("fish_room", 16340, END, FISH, "section"),
    ]
    return plan(BRANCH, END, trials, anchors, ((16160, 16169), (16181, 16185)))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--seed", required=True, choices=SEEDS)
    args = parser.parse_args()
    movie, digest = SEEDS[args.seed]
    assert sha(movie) == digest and sha(PARENT) == PINS[PARENT]
    _, _, _, reference = HARNESS.read_movie(PARENT)
    config = configuration(reference)
    output = OUT / f"wall-{args.seed}.json"
    with output.open("x") as stream:
        stream.write(json.dumps(config, indent=2) + "\n")
    subprocess.run([sys.executable, "scripts/try_inputs_v2.py", "--movie", str(movie),
                    "--config", str(output), "--out", str(OUT / f"wall-{args.seed}-001"),
                    "--timeout", "240"], cwd=ROOT, check=True)


if __name__ == "__main__":
    main()
