#!/usr/bin/env python3
"""Compare two later stock NES 4-2 brick-strip takeoffs."""

import argparse
import json
from itertools import product
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory


ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "experiments/E151-four-two-second-strip-underpass"))
from underpass import B, BRANCH, LB, MOVIE, MOVIE_SHA256, RB, digest, edits, event


OUT = ROOT / "local/experiments/E217"
END = 6982
LRB = "RL....B."


def configuration(launch):
    distinct = {}
    for prep, hold, offset, length, coast, turn in product(
        (RB, LB), (10, 11, 12), (0, 1, 3, 5), range(3, 9), (0, 1, 3), (17, 18)
    ):
        pads = []
        brake = launch + offset
        for frame in range(BRANCH + 1, END + 1):
            if frame == launch - 1:
                pad = prep
            elif brake <= frame < brake + length or frame == launch + turn:
                pad = LB
            elif brake + length <= frame < brake + length + coast or launch + turn < frame < launch + 25:
                pad = B
            elif launch + 36 <= frame < launch + 40:
                pad = LRB
            else:
                pad = RB
            if launch <= frame < launch + hold:
                pad = pad[:-1] + "A"
            pads.append(pad)
        label = f"prep{int(prep == LB)}-a{hold}-l{offset}-n{length}-c{coast}-t{turn}"
        distinct.setdefault(tuple(pads), label)
    trials = [dict(id=label, edits=edits(pads)) for pads, label in distinct.items()]
    assert len(trials) <= 864
    windows = ((6937, 6952), (6960, 6968), (END, END))
    return dict(
        schema_version=2, branch_frame=BRANCH, end_frame=END, trials=trials,
        milestones=[
            event("first-stop", 6937, 6952, {"0x0785": 16, "0x0057": 0}),
            event("held", 6953, 6968, {"0x0785": 1}),
            event("live", END, END, {}),
        ],
        references={}, continuations=[],
        trace_windows=[dict(start_frame=first, end_frame=last) for first, last in windows],
        limits=dict(max_episodes=len(trials) + 1,
                    max_emulated_frames=BRANCH + (len(trials) + 2) * (END - BRANCH)),
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("launch", type=int, choices=(6926, 6927))
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    assert digest(MOVIE) == MOVIE_SHA256
    config = json.dumps(configuration(args.launch), indent=2) + "\n"
    command = [sys.executable, "scripts/try_inputs_v2.py", "--movie", str(MOVIE)]
    if args.check:
        with TemporaryDirectory() as folder:
            path = Path(folder) / "late.json"
            path.write_text(config)
            subprocess.run([*command, "--config", str(path), "--check"], cwd=ROOT, check=True)
        return
    OUT.mkdir(parents=True, exist_ok=True)
    path = OUT / f"late-{args.launch}.json"
    with path.open("x") as stream:
        stream.write(config)
    subprocess.run([*command, "--config", str(path), "--out", str(OUT / f"late-{args.launch}-001"),
                    "--timeout", "180"], cwd=ROOT, check=True)


if __name__ == "__main__":
    main()
