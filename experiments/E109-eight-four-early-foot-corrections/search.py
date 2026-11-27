#!/usr/bin/env python3
"""Replay NES controller schedules around the raised-pipe foothold."""

import argparse
from hashlib import sha256
from itertools import groupby, product
import json
from pathlib import Path
import subprocess
import sys


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from try_inputs import BUTTONS, read_movie  # noqa: E402


MOVIE = ROOT / "experiments/E088-second-room-startup-force/candidates/one-hop-past-plant.fm2"
MOVIE_HASH = "7578ab7bc7f9364ad18b0a426131657caeb5637d4d0a24c72144a4e5ddbe9897"
OUT = ROOT / "local/experiments/E109"
BRANCH, END = 16131, 16170
A, B, LEFT, RIGHT = 1, 2, 64, 128
RUN = RIGHT | B
ROOM = {
    "0x075f": 7, "0x075c": 3, "0x0770": 1, "0x0772": 3,
    "0x000e": 8, "0x074e": 3, "0x0750": 101, "0x0751": 12,
    "0x006d": 9, "0x00b5": 1,
}
APPROACHES = ("run", "coast", "coast-pulse")
PULSES = {"left": (LEFT,), "left-two": (LEFT, LEFT), "left-right": (LEFT, RIGHT)}


def button_text(mask):
    return "".join(button if mask & (1 << (7 - i)) else "."
                   for i, button in enumerate(BUTTONS))


def config():
    original = tuple(row[1] for row in read_movie(MOVIE)[3][BRANCH:END])
    trials, seen = [], set()
    for jump, hold, approach, trigger, (pulse, directions) in product(
            range(16132, 16136), range(27, 36), APPROACHES, range(16164, 16167),
            PULSES.items()):
        pads = dict.fromkeys(range(BRANCH + 1, END + 1), 0)
        for frame in range(BRANCH + 1, 16164):
            if approach == "run" or frame < jump + 11:
                pads[frame] = RUN
            elif approach == "coast-pulse" and frame == 16157:
                pads[frame] = RIGHT
        for index, direction in enumerate(directions):
            pads[trigger + index] = direction
        for frame in range(jump, min(END + 1, jump + hold)):
            pads[frame] |= A
        history = tuple(pads.values())
        if history in seen:
            continue
        assert history != original
        seen.add(history)
        edits = []
        for mask, group in groupby(pads, key=pads.__getitem__):
            frames = list(group)
            edits.append(dict(frame=frames[0], length=len(frames), buttons=button_text(mask)))
        label = f"j{jump}-a{hold}-{approach}-t{trigger}-{pulse}"
        trials.append(dict(id=label, edits=edits))
    return dict(
        schema_version=2, branch_frame=BRANCH, end_frame=END, trials=trials,
        milestones=[
            dict(id="foot_correction", kind="diagnostic", start_frame=16163, end_frame=END,
                 when={**ROOM, "0x0086": {"min": 116, "max": 130},
                       "0x00ce": {"min": 85, "max": 95}, "0x0057": 0,
                       "0x0045": 2, "0x0490": 253, "0x0785": 16}),
            dict(id="ground", kind="diagnostic", start_frame=16163, end_frame=END,
                 when={**ROOM, "0x00ce": 96, "0x001d": 0,
                       "0x0086": {"min": 114, "max": 132}}),
        ],
        references={}, continuations=[],
        trace_windows=[dict(start_frame=16161, end_frame=END)],
        limits=dict(max_episodes=len(trials) + 1,
                    max_emulated_frames=BRANCH + (len(trials) + 2) * (END - BRANCH)),
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    assert sha256(MOVIE.read_bytes()).hexdigest() == MOVIE_HASH
    job = config()
    print(f"{len(job['trials'])} changed histories, {job['limits']}", flush=True)
    if args.check:
        return
    OUT.mkdir(parents=True, exist_ok=True)
    output = OUT / "scout.json"
    with output.open("x") as stream:
        stream.write(json.dumps(job, indent=2) + "\n")
    subprocess.run([sys.executable, "scripts/try_inputs_v2.py", "--movie", str(MOVIE),
                    "--config", str(output), "--out", str(OUT / "scout-001"),
                    "--timeout", "180"], cwd=ROOT, check=True)


if __name__ == "__main__":
    main()
