#!/usr/bin/env python3
"""Test early NES opening hops against the first castle stair."""

import argparse
from hashlib import sha256
from itertools import groupby, product
import json
from pathlib import Path
import subprocess
import sys


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
OUT = ROOT / "local/experiments/E115"
MOVIE = ROOT / "movies/reference/happylee-smb-warps-1715M.fm2"
MOVIE_HASH = "66f28af696f95f642ae962829d51a4d7071ee3255cf39b277c84c6f3ff6e191b"
BRANCH, END = 15223, 15275
NEUTRAL, RIGHT, LEFT = "........", "R.......", ".L......"
BOTH, RUN = "RL......", "R.....B."
ROOM = {
    "0x075f": 7, "0x075c": 3, "0x0770": 1, "0x0772": 3, "0x000e": 8,
    "0x074e": 3, "0x00b5": 1, "0x006d": 0,
}
LAUNCHES = {
    "direct-neutral": (15224, NEUTRAL, NEUTRAL),
    "direct-right": (15224, RIGHT, RIGHT),
    "direct-left": (15224, LEFT, LEFT),
    "direct-both": (15224, BOTH, BOTH),
    "prepared-both": (15225, BOTH, RIGHT),
    "prepared-left": (15225, LEFT, RIGHT),
    "prepared-right": (15225, RIGHT, RIGHT),
    "prepared-run": (15225, RUN, RIGHT),
}
PULSES = [("steady", 0, 0, NEUTRAL)] + [
    (f"{kind}-{start}-n{length}", start, length, pad)
    for start, length, (kind, pad) in product(
        range(15227, 15243, 3), range(1, 5), (("coast", NEUTRAL), ("brake", LEFT))
    )
]


def trial(launch, hold, pulse):
    jump, prep, takeoff = LAUNCHES[launch]
    pulse_name, start, length, pad = pulse
    pads = dict.fromkeys(range(BRANCH + 1, END + 1), RUN)
    pads.update({BRANCH + 1: prep, jump: takeoff})
    pads.update(dict.fromkeys(range(start, start + length), pad))
    for frame in range(jump, jump + hold):
        pads[frame] = pads[frame][:-1] + "A"
    edits = []
    for buttons, group in groupby(pads, key=pads.__getitem__):
        frames = list(group)
        edits.append(dict(frame=frames[0], length=len(frames), buttons=buttons))
    return dict(id=f"{launch}-a{hold}-{pulse_name}", edits=edits)


def config(family):
    launches = [name for name in LAUNCHES if name.startswith(family + "-")]
    trials = [trial(*choices) for choices in product(launches, range(1, 5), PULSES)]
    assert len(trials) == len({json.dumps(test["edits"]) for test in trials}) == 784
    profiles = {
        "middle_step": {**ROOM, "0x00ce": 96, "0x001d": 0, "0x0086": {"min": 36, "max": 60}},
        "cap": {**ROOM, "0x0057": 40},
    }
    return dict(
        schema_version=2, branch_frame=BRANCH, end_frame=END, trials=trials,
        milestones=[dict(id=name, kind="diagnostic", start_frame=BRANCH + 1,
                         end_frame=END, when=when) for name, when in profiles.items()],
        references={}, continuations=[],
        trace_windows=[dict(start_frame=BRANCH + 1, end_frame=END)],
        limits=dict(max_episodes=len(trials) + 1,
                    max_emulated_frames=BRANCH + (len(trials) + 2) * (END - BRANCH)),
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("family", choices=("direct", "prepared"))
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    assert sha256(MOVIE.read_bytes()).hexdigest() == MOVIE_HASH
    job = config(args.family)
    print(len(job["trials"]), job["limits"], flush=True)
    if args.check:
        return
    OUT.mkdir(parents=True, exist_ok=True)
    cfg = OUT / f"{args.family}.json"
    with cfg.open("x") as stream:
        stream.write(json.dumps(job, indent=2) + "\n")
    subprocess.run([sys.executable, "scripts/try_inputs_v2.py", "--movie", str(MOVIE),
                    "--config", str(cfg), "--out", str(OUT / f"{args.family}-001"),
                    "--timeout", "180"], cwd=ROOT, check=True)


if __name__ == "__main__":
    main()
