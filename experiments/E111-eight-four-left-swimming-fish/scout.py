#!/usr/bin/env python3
"""Check stationary NES fish spawns with recorded controller inputs."""

import argparse
from hashlib import sha256
from itertools import groupby, product
import json
from pathlib import Path
import subprocess
import sys


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
LOCAL = ROOT / "local" / "experiments"
OUT = LOCAL / "E111"
END = 16530
RUN, LEFT, BOTH, B = "R.....B.", ".L....B.", "RL....B.", "......B."
ROOM = {"0x075f": 7, "0x075c": 3, "0x0770": 1, "0x0772": 3,
        "0x074e": 3, "0x000e": 8, "0x00b5": 1}
MOVIES = {
    "early": (
        ROOT / "movies/reference/happylee-smb-warps-1715M.fm2",
        "66f28af696f95f642ae962829d51a4d7071ee3255cf39b277c84c6f3ff6e191b",
        16425, range(16429, 16441), range(16448, 16457), 16457,
    ),
    "late": (
        LOCAL / "E105/scout-001/candidates/left-16422-h7-p4.fm2",
        "dddeb8cc8f93652c28ee63ed3a557db17c70994477dfa22bda46b4803dfb81eb",
        16441, range(16442, 16462), range(16464, 16474), 16474,
    ),
}


def row(address):
    return f"0x{address:04x}"


def trial(branch, brake, stop, recovery, first):
    pads = dict.fromkeys(range(branch + 1, END + 1), RUN)
    for frame in range(brake, stop):
        pads[frame] = LEFT
    pads[brake] = first
    for frame in range(stop, recovery):
        pads[frame] = B
    edits = []
    for buttons, group in groupby(pads, key=pads.__getitem__):
        frames = list(group)
        edits.append(dict(frame=frames[0], length=len(frames), buttons=buttons))
    preparation = "left" if first == LEFT else "both"
    return dict(id=f"{preparation}-{brake}-stop{stop}", edits=edits)


def config(group):
    _, _, branch, brake, stop, recovery = MOVIES[group]
    trials = [trial(branch, first, rest, recovery, prep)
              for first, rest, prep in product(brake, stop, (LEFT, BOTH))]
    births = []
    for slot in range(4):
        births.append(dict(
            id=f"left_birth_{slot}", kind="diagnostic", start_frame=max(16436, branch + 1),
            end_frame=16515,
            when={**ROOM, "0x0057": 0, row(0x0F + slot): 1, row(0x16 + slot): 20,
                  row(0xCF + slot): 248, row(0xA0 + slot): 251, row(0x46 + slot): 2,
                  row(0x58 + slot): {"min": 128, "max": 255}},
        ))
    return dict(
        schema_version=2, branch_frame=branch, end_frame=END, trials=trials,
        milestones=births, references={}, continuations=[],
        trace_windows=[dict(start_frame=max(16436, branch + 1), end_frame=16478),
                       dict(start_frame=16494, end_frame=16515)],
        limits=dict(max_episodes=len(trials) + 1,
                    max_emulated_frames=branch + (len(trials) + 2) * (END - branch)),
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("group", choices=MOVIES, nargs="?")
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    if not args.check and args.group is None:
        parser.error("Choose a birth family")
    for group in (args.group,) if args.group else MOVIES:
        movie, expected, *_ = MOVIES[group]
        assert sha256(movie.read_bytes()).hexdigest() == expected
        job = config(group)
        print(group, len(job["trials"]), job["limits"], flush=True)
        if args.check:
            continue
        OUT.mkdir(parents=True, exist_ok=True)
        cfg = OUT / f"scout-{group}.json"
        with cfg.open("x") as stream:
            stream.write(json.dumps(job, indent=2) + "\n")
        subprocess.run([sys.executable, "scripts/try_inputs_v2.py", "--movie", str(movie),
                        "--config", str(cfg), "--out", str(OUT / f"scout-{group}-001"),
                        "--timeout", "180"], cwd=ROOT, check=True)


if __name__ == "__main__":
    main()
