#!/usr/bin/env python3
"""Try the water-pipe return from the verified stock-game early running floor."""

import argparse
from itertools import product
import json
from pathlib import Path
import subprocess
import sys
import tempfile

from scout import CASTLE, DEST, HERE, IDLE, LA, LB, LR, OUT, ROOT, digest, spans


MOVIE = HERE / "candidates/earlier-running-floor.fm2"
MOVIE_SHA = "5d331f2362f46a3e289c051493dc786691615265acdce628215e41dad003969f"
BRANCH, END = 16531, 16724
R, D, LDB = "R.......", "..D.....", ".LD...B."
PREPS = {"direct": (), "right": (R,), "both": (LR,), "left": (LB,), "coast": (IDLE,),
         "left-right": (LB, R), "left-both": (LB, LR), "left-left": (LB, LB),
         "right-left": (R, LB), "coast-right": (IDLE, R), "coast-left": (IDLE, LB)}


def config():
    trials = []
    for (name, masks), hold, coast, pulse in product(PREPS.items(), range(4, 9), (False, True), (D, LDB)):
        jump = BRANCH + 1 + len(masks)
        pads = dict(enumerate(masks, start=BRANCH + 1))
        pads.update(dict.fromkeys(range(jump, jump + hold), LA))
        pads.update(dict.fromkeys(range(jump + hold, 16548), LB))
        if coast:
            pads.update(dict.fromkeys(range(16545, 16548), IDLE))
        pads[16548] = pulse
        pads.update(dict.fromkeys(range(16549, 16552), D))
        trials.append(dict(id=f"{name}-h{hold}-c{int(coast)}-{'down' if pulse == D else 'left-down'}",
                           edits=spans(pads)))
    assert len(trials) == len({json.dumps(trial["edits"]) for trial in trials}) == 220
    room = {**CASTLE, **DEST, "0x006d": 13, "0x00b5": 1}
    profiles = (("return-clear", 16538, 16547,
                 {**room, "0x000e": 8, "0x00ce": {"min": 70, "max": 87},
                  "0x0086": {"min": 68, "max": 93}, "0x0490": 255}, "diagnostic"),
                ("water-pipe", 16547, 16554, {**room, "0x000e": 3, "0x00ce": 80}, "diagnostic"),
                ("water-ready", 16716, END,
                 {**CASTLE, **DEST, "0x074e": 0, "0x000e": 8, "0x006d": 0, "0x0086": 56}, "section"))
    return dict(schema_version=2, branch_frame=BRANCH, end_frame=END, trials=trials,
                milestones=[dict(id=label, kind=kind, start_frame=first, end_frame=last, when=when)
                            for label, first, last, when, kind in profiles], references={}, continuations=[],
                trace_windows=[dict(start_frame=16531, end_frame=16534),
                               dict(start_frame=16540, end_frame=16550)],
                limits=dict(max_episodes=len(trials) + 1,
                            max_emulated_frames=BRANCH + (len(trials) + 2) * (END - BRANCH)))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    assert digest(MOVIE) == MOVIE_SHA
    command = [sys.executable, "scripts/try_inputs_v2.py", "--movie", str(MOVIE)]
    job = config()
    if args.check:
        with tempfile.TemporaryDirectory() as temp:
            cfg = Path(temp) / "return.json"
            cfg.write_text(json.dumps(job, indent=2) + "\n")
            subprocess.run([*command, "--config", str(cfg), "--check"], cwd=ROOT, check=True)
        return
    cfg = OUT / "return.json"
    with cfg.open("x") as stream:
        stream.write(json.dumps(job, indent=2) + "\n")
    subprocess.run([*command, "--config", str(cfg), "--out", str(OUT / "return-001"), "--timeout", "180"],
                   cwd=ROOT, check=True)


if __name__ == "__main__":
    main()
