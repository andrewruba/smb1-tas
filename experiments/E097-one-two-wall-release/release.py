#!/usr/bin/env python3
"""Observe Mario's 1-2 wall exit under three varied controller input rows."""

from hashlib import sha256
from itertools import product
import json
from pathlib import Path
import subprocess
import sys


ROOT = Path(__file__).resolve().parents[2]
MOVIE = ROOT / (
    "experiments/E087-one-two-early-seam-rebound/candidates/stock-clock-early-crossing.fm2"
)
MOVIE_SHA256 = "c0bca3b54fccc929987932f047a6e0e51306d5c82f37c484c640c78c8fdb60a1"
BRANCH, END = 3586, 3662
RIGHT_B = "R.....B."
MASKS = {
    "rb": RIGHT_B,
    "r": "R.......",
    "lr": "RL......",
    "lrb": "RL....B.",
    "l": ".L......",
    "n": "........",
}
PLAY = {"0x075f": 0, "0x075c": 1, "0x0770": 1, "0x0772": 3,
        "0x000e": 8, "0x00b5": 1, "0x074e": 2}


def plan():
    trials = []
    for sequence in product(MASKS, repeat=3):
        edits = [dict(frame=frame, length=1, buttons=MASKS[label])
                 for frame, label in enumerate(sequence, start=BRANCH + 1)]
        edits.append(dict(frame=3590, length=END - 3589, buttons=RIGHT_B))
        trials.append(dict(id="-".join(sequence), edits=edits))

    crossing = {**PLAY, "0x006d": 10, "0x0086": {"min": 128, "max": 255}}
    return dict(
        schema_version=2, branch_frame=BRANCH, end_frame=END, trials=trials,
        milestones=[
            dict(id="exit_crossing", kind="diagnostic", start_frame=BRANCH + 1,
                 end_frame=END, when=crossing),
            dict(id="scroll_unblocked", kind="diagnostic", start_frame=BRANCH + 1,
                 end_frame=END, when={**PLAY, "0x0785": 0}),
        ],
        trace_windows=[dict(start_frame=start, end_frame=end)
                       for start, end in ((3587, 3595), (3599, 3604), (3635, 3635), (END, END))],
        references={}, continuations=[],
        limits=dict(max_episodes=len(trials) + 1,
                    max_emulated_frames=BRANCH + (len(trials) + 2) * (END - BRANCH)),
    )


def main():
    assert sha256(MOVIE.read_bytes()).hexdigest() == MOVIE_SHA256
    output = ROOT / "local/experiments/E097"
    output.mkdir(parents=True, exist_ok=True)
    config = output / "release.json"
    config.write_text(json.dumps(plan(), indent=2) + "\n")
    subprocess.run([
        sys.executable, "scripts/try_inputs_v2.py", "--movie", str(MOVIE),
        "--config", str(config), "--out", str(output / "release-001"), "--timeout", "240",
    ], cwd=ROOT, check=True)


if __name__ == "__main__":
    main()
