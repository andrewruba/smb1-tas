#!/usr/bin/env python3
"""Check stock NES controller histories for the higher bonus-room wall support."""

import argparse
from hashlib import sha256
from itertools import groupby, product
import json
from pathlib import Path
import subprocess
import sys


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
OUT = ROOT / "local/experiments/E110"
MOVIE = ROOT / "movies/reference/happylee-smb-warps-1715M.fm2"
MOVIE_HASH = "66f28af696f95f642ae962829d51a4d7071ee3255cf39b277c84c6f3ff6e191b"
BRANCH, END = 655, 800
LEFT, RIGHT, NEUTRAL = ".L......", "R.......", "........"
RUN, BOTH, JUMP = "R.....B.", "RL....B.", "R.....BA"
ROOM = {"0x075f": 0, "0x075c": 0, "0x0770": 1, "0x0772": 3, "0x074e": 2,
        "0x0750": 165, "0x0751": 10, "0x006d": 0, "0x00b5": 1}


def prefix(name):
    pads = dict.fromkeys(range(BRANCH + 1, 674), LEFT)
    pads[656] = NEUTRAL
    if name == "coast-663":
        pads[663] = NEUTRAL
    elif name == "coast-664":
        pads[664] = NEUTRAL
    elif name == "force":
        pads[665] = NEUTRAL
        pads[673] = RIGHT
    return pads


def trial(pads, departure, start, hold, label):
    history = dict(pads)
    history.update(dict.fromkeys(range(674, END + 1), RUN))
    history[674] = departure
    for frame in range(start, start + hold):
        history[frame] = JUMP
    edits = []
    for buttons, group in groupby(history, key=history.__getitem__):
        frames = list(group)
        edits.append(dict(frame=frames[0], length=len(frames), buttons=buttons))
    return dict(id=label, edits=edits)


def config():
    trials = []
    for name in ("coast-663", "coast-664", "continuous-left", "force"):
        pads = prefix(name)
        for hold in (1, 6, 14, 32):
            trials.append(trial(pads, RUN, 674, hold, f"{name}-direct-{hold}"))
        for (mode, departure), (start, hold) in product(
                (("run", RUN), ("both", BOTH)),
                ((0, 0), *product((705, 706, 707), (1, 6, 14)))):
            trials.append(trial(pads, departure, start, hold, f"{name}-{mode}-a{start}h{hold}"))
    assert len(trials) == len({json.dumps(row["edits"]) for row in trials}) == 96
    ground = {**ROOM, "0x000e": 8, "0x001d": 0}
    profiles = (
        ("wall", 660, 688, {**ground, "0x0086": {"min": 0, "max": 14},
                             "0x00ce": {"min": 64, "max": 160}}),
        ("shelf", 674, 758, {**ground, "0x0086": {"min": 52, "max": 172},
                              "0x00ce": 128}),
        ("bottom", 674, 758, {**ground, "0x00ce": 176}),
        ("pipe", 730, END, {**ROOM, "0x000e": 2, "0x00ce": 176}),
    )
    return dict(
        schema_version=2, branch_frame=BRANCH, end_frame=END, trials=trials,
        milestones=[dict(id=name, kind="diagnostic", start_frame=first, end_frame=last, when=when)
                    for name, first, last, when in profiles],
        references={}, continuations=[],
        trace_windows=[dict(start_frame=670, end_frame=708),
                       dict(start_frame=753, end_frame=766)],
        limits=dict(max_episodes=len(trials) + 1,
                    max_emulated_frames=BRANCH + (len(trials) + 2) * (END - BRANCH)),
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    assert sha256(MOVIE.read_bytes()).hexdigest() == MOVIE_HASH
    job = config()
    print(f"{len(job['trials'])} changed histories, {job['limits']}", flush=True)
    if args.check:
        return
    OUT.mkdir(parents=True, exist_ok=True)
    cfg = OUT / "scout.json"
    with cfg.open("x") as stream:
        stream.write(json.dumps(job, indent=2) + "\n")
    subprocess.run([sys.executable, "scripts/try_inputs_v2.py", "--movie", str(MOVIE),
                    "--config", str(cfg), "--out", str(OUT / "scout-001"),
                    "--timeout", "180"], cwd=ROOT, check=True)


if __name__ == "__main__":
    main()
