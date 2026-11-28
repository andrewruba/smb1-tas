#!/usr/bin/env python3
"""Screen stock World 4-2 ceiling-limited running hops off the upper shelf."""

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
RB, RBA, LB = "R.....B.", "R.....BA", ".L....B."
ROOM = {"0x075f": 3, "0x075c": 1, "0x0770": 1, "0x0772": 3, "0x074e": 2, "0x000e": 8,
        "0x00b5": 1}


def digest(path):
    with path.open("rb") as stream:
        return file_digest(stream, "sha256").hexdigest()


def edits(pads):
    start = BRANCH + 1
    for buttons, group in groupby(pads.values()):
        length = sum(1 for _ in group)
        yield dict(frame=start, length=length, buttons=buttons)
        start += length
    assert start == END + 1


def config():
    running = dict.fromkeys(range(BRANCH + 1, END + 1), RB)
    trials = [dict(id="run-off", edits=list(edits(running)))]
    for launch, hold, prep in product(range(6889, 6898), range(1, 21), ("none", "left")):
        if prep == "left" and launch == BRANCH + 1:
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
    return dict(schema_version=2, branch_frame=BRANCH, end_frame=END, trials=trials, references={},
                continuations=[],
                milestones=[dict(id=name, kind="diagnostic", start_frame=first, end_frame=last, when=when)
                            for name, first, last, when in events],
                trace_windows=[dict(start_frame=first, end_frame=last) for first, last in
                               ((BRANCH, BRANCH), (6900, 6914), (6915, 6925), (END, END))],
                limits=dict(max_episodes=len(trials) + 1,
                            max_emulated_frames=BRANCH + (len(trials) + 2) * (END - BRANCH)))


def main():
    assert digest(MOVIE) == MOVIE_SHA
    OUT.mkdir(parents=True, exist_ok=True)
    path = OUT / "descent.json"
    with path.open("x") as stream:
        json.dump(config(), stream, indent=2)
        stream.write("\n")
    subprocess.run([sys.executable, "scripts/try_inputs_v2.py", "--movie", str(MOVIE),
                    "--config", str(path), "--out", str(OUT / "descent-001"), "--timeout", "180"],
                   cwd=ROOT, check=True)


if __name__ == "__main__":
    main()
