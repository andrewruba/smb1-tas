#!/usr/bin/env python3
"""Test ordinary NES jumps toward the verified left-swimming fish."""

import argparse
from hashlib import sha256
from itertools import groupby, product
import json
import subprocess
import sys

from scout import LEFT, OUT, ROOM, ROOT, RUN


END = 16550
SEEDS = {
    "early": ("early", "left-16434-stop16450", 16453, range(16486, 16501),
              "078e4e77d7b847b304d358dfcc9e419b0f25ce42efc337d7415bb045210cd060"),
    "next": ("early", "left-16434-stop16449", 16454, range(16486, 16501),
             "496b90f1e542c2377ce2c1b8b736949812f63b844b4a38a647e27b40e2cc52a0"),
    "late": ("late", "both-16461-stop16471", 16472, range(16494, 16511),
             "207be1eece103b84b3348aaa84442a7f4aa3681cf48b7b9ea4bad9a35260cbbe"),
}


def config(branch, jumps):
    trials = []
    for jump, hold, recovery, turn in product(jumps, (4, 8, 12, 18),
                                               ("run", "hop"), (0, 16508, 16514, 16520)):
        pads = dict.fromkeys(range(branch + 1, END + 1), RUN)
        if turn:
            for frame in range(turn, END + 1):
                pads[frame] = LEFT
        if recovery == "hop":
            pads[branch + 1] = "RL......"
            pads[branch + 2] = "R.....BA"
        for frame in range(jump, min(END + 1, jump + hold)):
            pads[frame] = pads[frame][:-1] + "A"
        edits = []
        for mask, group in groupby(pads, key=pads.__getitem__):
            frames = list(group)
            edits.append(dict(frame=frames[0], length=len(frames), buttons=mask))
        trials.append(dict(id=f"{recovery}-j{jump}-h{hold}-t{turn}", edits=edits))
    return dict(
        schema_version=2, branch_frame=branch, end_frame=END, trials=trials,
        milestones=[
            dict(id="fish_stomp", kind="diagnostic", start_frame=16485, end_frame=END,
                 when={**ROOM, "0x0019": 20, "0x0021": 32, "0x009f": 253}),
            dict(id="water_loaded", kind="diagnostic", start_frame=16490, end_frame=END,
                 when={**ROOM, "0x0750": 2, "0x0751": 0}),
        ],
        references={}, continuations=[],
        trace_windows=[dict(start_frame=16490, end_frame=16498),
                       dict(start_frame=16500, end_frame=16518),
                       dict(start_frame=16546, end_frame=16550)],
        limits=dict(max_episodes=len(trials) + 1,
                    max_emulated_frames=branch + (len(trials) + 2) * (END - branch)),
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("seed", choices=SEEDS, nargs="?")
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    if args.seed is None and not args.check:
        parser.error("Choose a measured birth")
    for seed in (args.seed,) if args.seed else SEEDS:
        family, source, branch, jumps, expected = SEEDS[seed]
        movie = OUT / f"scout-{family}-001" / "candidates" / f"{source}.fm2"
        assert sha256(movie.read_bytes()).hexdigest() == expected
        job = config(branch, jumps)
        print(seed, len(job["trials"]), job["limits"], flush=True)
        if args.check:
            continue
        cfg = OUT / f"contact-{seed}.json"
        with cfg.open("x") as stream:
            stream.write(json.dumps(job, indent=2) + "\n")
        subprocess.run([sys.executable, "scripts/try_inputs_v2.py", "--movie", str(movie),
                        "--config", str(cfg), "--out", str(OUT / f"contact-{seed}-001"),
                        "--timeout", "180"], cwd=ROOT, check=True)


if __name__ == "__main__":
    main()
