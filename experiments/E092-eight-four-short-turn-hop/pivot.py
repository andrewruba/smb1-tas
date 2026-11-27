#!/usr/bin/env python3
"""Test first turnaround hops on the 8-4 fish-room floor."""

import argparse
from hashlib import sha256
from itertools import groupby, product
import json
from pathlib import Path
import subprocess
import sys


ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "local/experiments/E092"
START, END = 16492, 16534
PARENTS = {
    "e066": ("E066-pipe-top-turn/candidates/early-floor-turn.fm2",
             "393d5a2a82f14efc33b834c4f7dec700986460cacde1f95423bbc12bff7782a2",
             (16493, 16494, 16495)),
    "e039": ("E039-turnback-input-beam/candidates/loaded-left-setup.fm2",
             "70229e23a247de60d7eeebae9b38618b504032b63b46bac999bf55877d83f58b",
             (None,)),
}
LEFT, JUMP = ".L....B.", ".L....BA"
PREPS = {"inherited": None, "right": "R.......", "both": "RL......", "both-b": "RL....B."}
ACTIVE = {"0x075f": 7, "0x075c": 3, "0x0770": 1, "0x0772": 3, "0x000e": 8,
          "0x074e": 3, "0x00b5": 1, "0x006d": 13}
LOADED = {**ACTIVE, "0x0750": 2, "0x0751": 0}
GROUND = {**LOADED, "0x001d": 0, "0x00ce": 128}


def configuration(parent, brakes):
    trials, seen = [], set()
    for brake, takeoff, hold, (prep_name, prep) in product(
        brakes, range(16503, 16514), range(1, 5), PREPS.items()
    ):
        masks = dict.fromkeys(range(brake, takeoff), LEFT) if brake is not None else {}
        if prep is not None:
            masks[takeoff - 1] = prep
        masks.update(dict.fromkeys(range(takeoff, takeoff + hold), JUMP))
        masks.update(dict.fromkeys(range(takeoff + hold, END + 1), LEFT))
        changes = tuple((frame, mask) for frame, mask in sorted(masks.items())
                        if mask != parent[frame - 1])
        if not changes or changes in seen:
            continue
        seen.add(changes)
        edits = []
        for _, group in groupby(enumerate(changes), lambda item: (item[1][0] - item[0], item[1][1])):
            sequence = [change for _, change in group]
            edits.append(dict(frame=sequence[0][0], length=len(sequence), buttons=sequence[0][1]))
        trials.append(dict(id=f"brake{brake or 'stock'}-j{takeoff}h{hold}-{prep_name}", edits=edits))
    events = [
        dict(id="water_loaded", kind="diagnostic", start_frame=START + 1, end_frame=END,
             when=LOADED),
        dict(id="left_floor", kind="diagnostic", start_frame=16503, end_frame=END,
             when={**GROUND, "0x0057": {"min": 216, "max": 255}}),
        dict(id="running_floor", kind="diagnostic", start_frame=16503, end_frame=END,
             when={**GROUND, "0x0057": {"min": 216, "max": 231}}),
    ]
    return dict(schema_version=2, branch_frame=START, end_frame=END, trials=trials,
                milestones=events, references={}, continuations=[],
                trace_windows=[dict(start_frame=16520, end_frame=END)],
                limits=dict(max_episodes=len(trials) + 1,
                            max_emulated_frames=START + (len(trials) + 2) * (END - START)))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("parent", choices=PARENTS, nargs="?")
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    if not args.check and args.parent is None:
        parser.error("Choose a parent for the gameplay batch")
    for name in (args.parent,) if args.parent else PARENTS:
        relative, digest, brakes = PARENTS[name]
        movie = ROOT / "experiments" / relative
        raw = movie.read_bytes()
        assert sha256(raw).hexdigest() == digest
        parent = [line.split("|")[2] for line in raw.decode().splitlines() if line.startswith("|")]
        config = configuration(parent, brakes)
        print(name, config["limits"], flush=True)
        if not args.check:
            OUT.mkdir(parents=True, exist_ok=True)
            job = OUT / f"pivot-{name}.json"
            with job.open("x") as stream:
                stream.write(json.dumps(config, indent=2) + "\n")
            subprocess.run([sys.executable, "scripts/try_inputs_v2.py", "--movie", str(movie),
                            "--config", str(job), "--out", str(OUT / f"pivot-{name}-001")],
                           cwd=ROOT, check=True)


if __name__ == "__main__":
    main()
