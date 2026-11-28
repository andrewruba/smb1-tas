#!/usr/bin/env python3
"""Compare stock NES steering between the 4-2 upper and lower brick rows."""

import argparse
import csv
from hashlib import file_digest
from itertools import groupby, product
import json
from pathlib import Path
import subprocess
import sys


ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "local/experiments/E187"
SCOUT_END, END = 6940, 6982
RB = "R.....B."
DIRECTIONS = ("......B.", ".L....B.", RB, "RL....B.")
ROOM = {"0x075f": 3, "0x075c": 1, "0x0770": 1, "0x0772": 3, "0x074e": 2,
        "0x000e": 8, "0x00b5": 1, "0x0750": 47, "0x0751": 0}
PARENTS = {
    "early": (ROOT / "experiments/E130-four-two-shelf-descent/candidates/upper-strip-transfer.fm2",
              "0af7d9c41a5e7ffedb01b5cd507e1c9a4c057e0323171314a0b9ee3c61e10882", 6920),
    "later": (ROOT / "experiments/E147-four-two-held-camera-recovery/candidates/last-hold.fm2",
              "9445e41dc8557f59a3ee5ec39dec9ca1c417ca5ea6a30e6e8a97a48886199318", 6921),
}


def digest(path):
    with path.open("rb") as stream:
        return file_digest(stream, "sha256").hexdigest()


def rows(path):
    with path.open(newline="") as stream:
        yield from csv.DictReader(stream)


def event(name, first, last, fields):
    return dict(id=name, start_frame=first, end_frame=last, kind="diagnostic", when={**ROOM, **fields})


def job(branch, end, trials, events, windows):
    return dict(schema_version=2, branch_frame=branch, end_frame=end, trials=trials, milestones=events,
                references={}, continuations=[],
                trace_windows=[dict(start_frame=first, end_frame=last) for first, last in windows],
                limits=dict(max_episodes=len(trials) + 1,
                            max_emulated_frames=branch + (len(trials) + 2) * (end - branch)))


def edits(pads, branch):
    frame = branch + 1
    result = []
    for buttons, group in groupby(pads):
        length = sum(1 for _ in group)
        result.append(dict(frame=frame, length=length, buttons=buttons))
        frame += length
    return result


def scout(seed, part):
    _, _, branch = PARENTS[seed]
    trials = []
    for choices in product(range(part * 2, part * 2 + 2), *([range(4)] * 4)):
        pads = [DIRECTIONS[choice] for choice in choices] + [RB] * (SCOUT_END - branch - 5)
        trials.append(dict(id="dir-" + "".join(map(str, choices)), edits=edits(pads, branch)))
    side = {"0x006d": 3, "0x0086": {"min": 30, "max": 40}, "0x00ce": {"min": 64, "max": 71},
            "0x0057": 0, "0x0490": 253, "0x0785": 16}
    ground = {"0x006d": 3, "0x0086": {"min": 32, "max": 60}, "0x00ce": 112, "0x001d": 0,
              "0x0490": 255, "0x0723": 0, "0x0785": {"min": 1, "max": 16}}
    events = [event("east-side", branch + 1, 6928, side), event("held-ground", branch + 1, SCOUT_END, ground),
              event("live-end", SCOUT_END, SCOUT_END, {})]
    return job(branch, SCOUT_END, trials, events, [(branch, 6928), (6930, SCOUT_END)])


def execute(label, movie, config):
    OUT.mkdir(parents=True, exist_ok=True)
    path = OUT / f"{label}.json"
    with path.open("x") as stream:
        json.dump(config, stream, indent=2)
        stream.write("\n")
    subprocess.run([sys.executable, "scripts/try_inputs_v2.py", "--movie", str(movie), "--config", str(path),
                    "--out", str(OUT / f"{label}-001"), "--timeout", "180"], cwd=ROOT, check=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("check", "scout"))
    parser.add_argument("--seed", choices=PARENTS)
    parser.add_argument("--part", type=int, choices=(0, 1))
    args = parser.parse_args()
    for movie, expected, _ in PARENTS.values():
        assert digest(movie) == expected
    if args.stage == "check":
        sys.path.insert(0, str(ROOT / "scripts"))
        from try_inputs_v2 import h, validate_config

        for seed, (movie, _, _) in PARENTS.items():
            _, _, _, inputs = h.read_movie(movie)
            for part in (0, 1):
                print(seed, part, validate_config(scout(seed, part), inputs)["bounds"])
        return
    if args.seed is None or args.part is None:
        parser.error("scout requires --seed and --part")
    execute(f"scout-{args.seed}-{args.part}", PARENTS[args.seed][0], scout(args.seed, args.part))


if __name__ == "__main__":
    main()
