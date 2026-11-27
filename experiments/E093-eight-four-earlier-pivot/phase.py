#!/usr/bin/env python3
"""Compare alternate controller inputs before the 8-4 fish-room turn hop."""

import argparse
from hashlib import sha256
from itertools import product
import json
from pathlib import Path
import subprocess
import sys


ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "local/experiments/E093"
BRANCH, END = 16474, 16534
PARENTS = {
    "e092": ("E092-eight-four-short-turn-hop/candidates/pivot.fm2",
             "95284997c3afd86074d98dd2b36b816508b4a2a970925115e0439a93210654f2"),
    "e063": ("E063-fish-room-camera-recross/candidates/early-skid-recross.fm2",
             "2ba20d3c9ec9b29b2d05968bf2e1eac483922eb374f54c9db37ce5554ff797e3"),
}
RUN, COAST, LEFT = "R.....B.", "......B.", ".L....B."
PAIRS = {"both-left": ("RL......", ".L....BA"), "right-left": (RUN, ".L....BA"),
         "recross": ("RL....B.", "R.....BA")}
ACTIVE = {"0x075f": 7, "0x075c": 3, "0x0770": 1, "0x0772": 3, "0x000e": 8,
          "0x074e": 3, "0x00b5": 1, "0x006d": 13}
LOADED = {**ACTIVE, "0x0750": 2, "0x0751": 0}
GROUND = {**LOADED, "0x001d": 0, "0x00ce": 128}


def configuration(parent):
    trials, seen = [], set()
    for coast, brake, jump, (mode, (prep, takeoff)) in product(
        range(17), range(16491, 16495), range(16509, 16513), PAIRS.items()
    ):
        masks = {}
        for frame in range(BRANCH + 1, jump - 1):
            if frame >= brake:
                pad = LEFT
            elif frame <= BRANCH + coast:
                pad = COAST
            else:
                pad = RUN
            masks[frame] = pad[:-1] + parent[frame - 1][-1]
        masks[jump - 1] = prep
        masks[jump] = takeoff
        masks.update(dict.fromkeys(range(jump + 1, END + 1), LEFT))
        changes = tuple((frame, pad) for frame, pad in masks.items() if pad != parent[frame - 1])
        if not changes or changes in seen:
            continue
        seen.add(changes)
        trials.append(dict(id=f"c{coast}-l{brake}-j{jump}-{mode}", edits=[
            dict(frame=frame, length=1, buttons=pad) for frame, pad in changes
        ]))
    events = [
        dict(id="water_loaded", kind="diagnostic", start_frame=16495, end_frame=END, when=LOADED),
        dict(id="left_floor", kind="diagnostic", start_frame=16503, end_frame=END,
             when={**GROUND, "0x0057": {"min": 216, "max": 255}}),
        dict(id="running_floor", kind="diagnostic", start_frame=16503, end_frame=END,
             when={**GROUND, "0x0057": {"min": 216, "max": 231}}),
    ]
    return dict(schema_version=2, branch_frame=BRANCH, end_frame=END, trials=trials,
                milestones=events, references={}, continuations=[], trace_windows=[
                    dict(start_frame=16508, end_frame=16512),
                    dict(start_frame=16529, end_frame=END),
                ], limits=dict(max_episodes=len(trials) + 1,
                               max_emulated_frames=BRANCH + (len(trials) + 2) * (END - BRANCH)))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("parent", choices=PARENTS, nargs="?")
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    if not args.check and args.parent is None:
        parser.error("Choose a parent for the gameplay batch")
    for name in (args.parent,) if args.parent else PARENTS:
        relative, expected = PARENTS[name]
        movie = ROOT / "experiments" / relative
        raw = movie.read_bytes()
        assert sha256(raw).hexdigest() == expected
        parent = [line.split("|")[2] for line in raw.decode().splitlines() if line.startswith("|")]
        config = configuration(parent)
        print(name, config["limits"], flush=True)
        if args.check:
            continue
        OUT.mkdir(parents=True, exist_ok=True)
        job = OUT / f"phase-{name}.json"
        with job.open("x") as stream:
            stream.write(json.dumps(config, indent=2) + "\n")
        subprocess.run([sys.executable, "scripts/try_inputs_v2.py", "--movie", str(movie),
                        "--config", str(job), "--out", str(OUT / f"phase-{name}-001")],
                       cwd=ROOT, check=True)


if __name__ == "__main__":
    main()
