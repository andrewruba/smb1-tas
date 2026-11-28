#!/usr/bin/env python3
"""Screen stock World 4-2 ceiling-limited running hops off the upper shelf."""

import argparse
from hashlib import file_digest
from itertools import groupby, product
import json
from pathlib import Path
import subprocess
import sys


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
OUT = ROOT / "local/experiments/E130"
MOVIE = ROOT / "experiments/E128-four-two-clip-steering/candidates/lower-launch.fm2"
MOVIE_SHA = "fe800c589e96fca8a297bfdfacbc36fa9c338351d6a3da5a177739aee74b9b07"
BRANCH, END = 6888, 6930
EARLY_MOVIE = HERE / "candidates/early-shelf-ground.fm2"
EARLY_SHA = "65669e2b491a168e0289148222e5e86699d0b5f7e17d3488f5490a672f17c5e6"
EARLY_BRANCH = 6885
RB, RBA, LB = "R.....B.", "R.....BA", ".L....B."
ROOM = {"0x075f": 3, "0x075c": 1, "0x0770": 1, "0x0772": 3, "0x074e": 2, "0x000e": 8,
        "0x00b5": 1}


def digest(path):
    with path.open("rb") as stream:
        return file_digest(stream, "sha256").hexdigest()


def edits(pads):
    start = next(iter(pads))
    for buttons, group in groupby(pads.values()):
        length = sum(1 for _ in group)
        yield dict(frame=start, length=length, buttons=buttons)
        start += length
    assert start == END + 1


def config(branch=BRANCH):
    launches = range(6889, 6898) if branch == BRANCH else range(6886, 6891)
    running = dict.fromkeys(range(branch + 1, END + 1), RB)
    trials = [dict(id="run-off", edits=list(edits(running)))]
    for launch, hold, prep in product(launches, range(1, 21), ("none", "left")):
        if prep == "left" and launch == branch + 1:
            continue
        pads = running.copy()
        if prep == "left":
            pads[launch - 1] = LB
        pads.update(dict.fromkeys(range(launch, launch + hold), RBA))
        trials.append(dict(id=f"j{launch}-h{hold}-{prep}", edits=list(edits(pads))))
    events = (("shelf-edge", 6903, 6904, ROOM),
              ("side-stop", 6908, 6919, {**ROOM, "0x0057": 0, "0x0785": 16}),
              ("lower-running-ground", 6915, END, {**ROOM, "0x00ce": 176, "0x001d": 0,
                                                   "0x0057": {"min": 39, "max": 40}}))
    return dict(schema_version=2, branch_frame=branch, end_frame=END, trials=trials, references={},
                continuations=[],
                milestones=[dict(id=name, kind="diagnostic", start_frame=first, end_frame=last, when=when)
                            for name, first, last, when in events],
                trace_windows=[dict(start_frame=first, end_frame=last) for first, last in
                               ((branch, branch), (6900, 6914), (6915, 6925), (END, END))],
                limits=dict(max_episodes=len(trials) + 1,
                            max_emulated_frames=branch + (len(trials) + 2) * (END - branch)))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--early", action="store_true")
    args = parser.parse_args()
    movie, movie_sha, branch, label = (EARLY_MOVIE, EARLY_SHA, EARLY_BRANCH, "early-descent") if args.early else (
        MOVIE, MOVIE_SHA, BRANCH, "descent")
    assert digest(movie) == movie_sha
    OUT.mkdir(parents=True, exist_ok=True)
    path = OUT / f"{label}.json"
    with path.open("x") as stream:
        json.dump(config(branch), stream, indent=2)
        stream.write("\n")
    subprocess.run([sys.executable, "scripts/try_inputs_v2.py", "--movie", str(movie),
                    "--config", str(path), "--out", str(OUT / f"{label}-001"), "--timeout", "180"],
                   cwd=ROOT, check=True)


if __name__ == "__main__":
    main()
