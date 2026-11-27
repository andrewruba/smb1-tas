#!/usr/bin/env python3
"""Observe Mario's first short jump from the 1-2 floor to the side pipe."""

from itertools import product
import json
import subprocess
import sys

from search import OUT, ROOT, digest


BRANCH, END = 3540, 3563
MOVIE = ROOT / "experiments/E075-one-two-upper-lift/candidates/upper-runoff.fm2"
SHA256 = "192d67f357bf1c7dc3c4a5b63210027400e56e9409fe20a7a6675a6ec00cfc55"


def plan():
    trials = []
    for start, hold in product(range(3544, 3553), range(1, 9)):
        edits = [dict(frame=BRANCH + 1, length=start-BRANCH-1, buttons="R.....B."),
                 dict(frame=start, length=hold, buttons="R.....BA"),
                 dict(frame=start+hold, length=END-start-hold+1, buttons="R.....B.")]
        trials.append(dict(id=f"j{start}h{hold}", edits=edits))
    support = {"0x075f": 0, "0x075c": 1, "0x0770": 1, "0x0772": 3, "0x000e": 8,
               "0x00b5": 1, "0x006d": 10, "0x0086": {"min": 84, "max": 104},
               "0x00ce": 96, "0x001d": 0}
    return dict(
        schema_version=2, branch_frame=BRANCH, end_frame=END, trials=trials,
        milestones=[dict(id="pipe_lip", kind="diagnostic", start_frame=3555,
                         end_frame=END, when=support)],
        trace_windows=[dict(start_frame=3555, end_frame=END)],
        references={}, continuations=[],
        limits=dict(max_episodes=len(trials)+1, max_emulated_frames=BRANCH+(len(trials)+2)*(END-BRANCH)),
    )


def main():
    assert digest(MOVIE) == SHA256
    OUT.mkdir(parents=True, exist_ok=True)
    config = OUT / "lip.json"
    config.write_text(json.dumps(plan(), indent=2) + "\n")
    subprocess.run([
        sys.executable, "scripts/try_inputs_v2.py", "--movie", str(MOVIE),
        "--config", str(config), "--out", str(OUT / "lip-001"), "--timeout", "240",
    ], cwd=ROOT, check=True)


if __name__ == "__main__":
    main()
