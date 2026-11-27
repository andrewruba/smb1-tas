#!/usr/bin/env python3
"""Check the flagpole base delay through the actual playable 8-3 split."""

import argparse
from hashlib import sha256
from itertools import product
import json
import subprocess
import sys

from base import OUT, PADS, ROOM, ROOT


SEEDS = {
    "near-low": ("c21-left-neutral-left", "8e36de73260b6d5580c85ff768e1c2800bbee747816026b45861af66799f9719"),
    "near-high": ("c1-left-neutral-left", "7fd775ac75cda8962194d2ca74bb24e36a6e66702fbfed97de55c7c159dee4fd"),
    "deep-low": ("c14-left-right-left", "fe9742c11df3fe586f8fba7e61fca01f0727963566796dfd06c865a7d5139002"),
    "deep-high": ("c1-left-right-left", "469cd49ae56e79fe180d8bb3b188ee73eda5f7242d4a378a72f2d33d7bb8597a"),
}
START, END = 12365, 13280
STEERING = {"neutral": PADS["neutral"], "right": PADS["right"], "run": "R.....B."}
NEXT = {"0x075f": 7, "0x075c": 2, "0x0770": 1, "0x0772": 3, "0x000e": 8,
        "0x074e": 1, "0x0750": 33, "0x0751": 8, "0x006d": 0}


def configuration(parent):
    trials = []
    waits = (*PADS, "alternating")
    delays = product(range(12370, 12375), waits, ("left", "both"), STEERING.items())
    immediate = ((12366, "neutral", "left", item) for item in STEERING.items())
    for jump, wait, takeoff, (steer_name, steer) in (*immediate, *delays):
        pads = dict.fromkeys(range(START + 1, 12379), PADS["neutral"])
        for frame in range(START + 1, jump):
            if wait == "alternating":
                pads[frame] = PADS["both" if (frame - START) % 2 else "right"]
            else:
                pads[frame] = PADS[wait]
        pads[jump] = PADS[takeoff][:-1] + "A"
        pads[jump + 2] = steer
        edits = [dict(frame=frame, length=1, buttons=pad) for frame, pad in sorted(pads.items())
                 if pad != parent[frame - 1]]
        if edits:
            trials.append(dict(id=f"j{jump}-{wait}-{takeoff}-{steer_name}", edits=edits))
    assert len(trials) == len({json.dumps(trial["edits"]) for trial in trials}) == 152
    ordinary = {**ROOM, "0x000e": 5}
    events = [
        dict(id="first_flag", kind="diagnostic", start_frame=12366, end_frame=12490,
             when={**ROOM, "0x000e": {"min": 4, "max": 5}, "0x001d": 3}),
        dict(id="direct_low", kind="diagnostic", start_frame=12366, end_frame=12490,
             when={**ordinary, "0x001d": 3, "0x00ce": {"min": 162, "max": 167}}),
        dict(id="convert", kind="diagnostic", start_frame=12367, end_frame=12650,
             when={**ordinary, "0x0746": 2}),
        dict(id="delay_timer", kind="diagnostic", start_frame=12700, end_frame=13130,
             when={**ordinary, "0x0746": 4}),
        dict(id="eight_three", kind="section", start_frame=13000, end_frame=END, when=NEXT),
    ]
    return dict(schema_version=2, branch_frame=START, end_frame=END, trials=trials,
                milestones=events, references={}, continuations=[],
                trace_windows=[dict(start_frame=12366, end_frame=12378)],
                limits=dict(max_episodes=len(trials) + 1,
                            max_emulated_frames=START + (len(trials) + 2) * (END - START)))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("seed", choices=SEEDS)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    trial, expected = SEEDS[args.seed]
    movie = OUT / "base-low-001" / "candidates" / f"{trial}.fm2"
    raw = movie.read_bytes()
    assert sha256(raw).hexdigest() == expected
    parent = [line.split("|")[2] for line in raw.decode().splitlines() if line.startswith("|")]
    job = configuration(parent)
    print(args.seed, job["limits"], flush=True)
    if not args.check:
        path = OUT / f"timing-{args.seed}.json"
        with path.open("x") as output:
            output.write(json.dumps(job, indent=2) + "\n")
        subprocess.run([sys.executable, "scripts/try_inputs_v2.py", "--movie", str(movie),
                        "--config", str(path), "--out", str(OUT / f"timing-{args.seed}-001")],
                       cwd=ROOT, check=True)


if __name__ == "__main__":
    main()
