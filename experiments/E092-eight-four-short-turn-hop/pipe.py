#!/usr/bin/env python3
"""Check the water-pipe return from five observed leftward landings."""

import argparse
from hashlib import sha256
from itertools import product
import json
import subprocess
import sys

from pivot import LEFT, LOADED, OUT, ROOT


SEEDS = {
    "early": ("e066", "brake16493-j16512h1-both", 16532,
              "95284997c3afd86074d98dd2b36b816508b4a2a970925115e0439a93210654f2"),
    "facing-right": ("e066", "brake16493-j16513h1-right", 16533,
                     "4612f29759a14413eb3d817c9be78188776c9ca496ebef0cf8de3f0d1521bb2c"),
    "facing-both": ("e066", "brake16493-j16513h1-both", 16533,
                    "936bda69cc181e2cc41b61969695d9d20849de63a9295ff91097783da8d57c5a"),
    "later-brake": ("e066", "brake16494-j16513h1-both", 16533,
                     "0c68dd7a1da244b7fd509667adcf5d2d1b816810405a68183e784fc086db6817"),
    "e039": ("e039", "brakestock-j16513h1-both", 16533,
             "7ebdb5c4d6ea6d785a2bd5956d847a8c9d36710afdf1dd91e1a36a57b1076421"),
}
END = 16731
RIGHT, RIGHT_B, NONE, DOWN = "R.......", "R.....B.", "........", "..D....."
ASCENTS = [("left", LEFT, 0), *(("coast", NONE, n) for n in (1, 3, 5)),
           *(("brake", RIGHT_B, n) for n in range(1, 5))]


def configuration(branch, parent):
    trials, seen = [], set()
    launches = [(frame, setup) for frame in range(branch + 1, 16537)
                for setup in ((LEFT,) if frame == branch + 1 else (LEFT, RIGHT))]
    for (takeoff, setup), hold, (label, steer, duration) in product(
        launches, range(3, 8), ASCENTS
    ):
        masks = dict.fromkeys(range(branch + 1, 16548), LEFT)
        if takeoff > branch + 1:
            masks[takeoff - 1] = setup
        for frame in range(takeoff, takeoff + max(hold, duration)):
            buttons = steer if frame < takeoff + duration else LEFT
            masks[frame] = buttons[:-1] + ("A" if frame < takeoff + hold else ".")
        masks.update(dict.fromkeys(range(16548, 16551), DOWN))
        changes = tuple((frame, mask) for frame, mask in sorted(masks.items())
                        if parent[frame - 1] != mask)
        assert changes and changes not in seen
        seen.add(changes)
        edits = [dict(frame=frame, length=1, buttons=mask) for frame, mask in changes]
        prep = "right" if setup == RIGHT else "left"
        trials.append(dict(id=f"j{takeoff}-{prep}-h{hold}-{label}{duration}",
                           edits=edits))
    return dict(schema_version=2, branch_frame=branch, end_frame=END, trials=trials,
                milestones=[
                    dict(id="water_pipe", kind="diagnostic", start_frame=16544, end_frame=16560,
                         when={**LOADED, "0x000e": 3}),
                    dict(id="water_ready", kind="section", start_frame=16695, end_frame=END,
                         when={**LOADED, "0x074e": 0, "0x006d": 0, "0x0086": 56}),
                ],
                references={}, continuations=[],
                trace_windows=[dict(start_frame=16544, end_frame=16550)],
                limits=dict(max_episodes=len(trials) + 1,
                            max_emulated_frames=branch + (len(trials) + 2) * (END - branch)))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("seed", choices=SEEDS)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    source, trial, branch, digest = SEEDS[args.seed]
    movie = OUT / f"pivot-{source}-001" / "candidates" / f"{trial}.fm2"
    raw = movie.read_bytes()
    assert sha256(raw).hexdigest() == digest
    parent = [line.split("|")[2] for line in raw.decode().splitlines() if line.startswith("|")]
    config = configuration(branch, parent)
    print(args.seed, config["limits"], flush=True)
    if not args.check:
        job = OUT / f"pipe-{args.seed}.json"
        with job.open("x") as stream:
            stream.write(json.dumps(config, indent=2) + "\n")
        subprocess.run([sys.executable, "scripts/try_inputs_v2.py", "--movie", str(movie),
                        "--config", str(job), "--out", str(OUT / f"pipe-{args.seed}-001")],
                       cwd=ROOT, check=True)


if __name__ == "__main__":
    main()
