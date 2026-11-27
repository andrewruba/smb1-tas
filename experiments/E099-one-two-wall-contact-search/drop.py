#!/usr/bin/env python3
"""Try Mario's drop and turn from the Y32 1-2 roof contact."""

from itertools import groupby, product
import json
from pathlib import Path
import subprocess
import sys

from search import OUT, ROOT, digest


BRANCH, END = 3662, 3758
MOVIE = Path(__file__).with_name("candidates") / "inside-roof.fm2"
SHA256 = "ae245daf52b25dcf3c83ae3cf52628f625aedc0be15efdb02877b71dc36662f8"
RUN = "R.....B."


def plan():
    trials = []
    launches = [(0, 0), *product(range(3668, 3673), (1, 2, 3, 5, 7))]
    turns = [(0, 0), *product(range(3714, 3723, 2), (0, 1, 3))]
    for (launch, hold), coast, (turn, turn_hold) in product(launches, (0, 1), turns):
        if not launch and coast:
            continue
        pads = dict.fromkeys(range(BRANCH + 1, END + 1), RUN)
        if launch:
            for frame in range(launch, launch + hold):
                pads[frame] = "R......A"
            if coast:
                pads[launch + hold] = "R......."
                for frame in range(launch + hold + 1, END + 1):
                    pads[frame] = "........"
        if turn:
            pads[turn] = "RL......"
            for frame in range(turn + 1, END + 1):
                pads[frame] = ".L.....A" if frame <= turn + turn_hold else ".L......"
        edits = []
        for mask, group in groupby(pads, key=pads.__getitem__):
            run = list(group)
            edits.append(dict(frame=run[0], length=len(run), buttons=mask))
        trials.append(dict(id=f"j{launch}h{hold}-c{coast}-t{turn}h{turn_hold}", edits=edits))

    play = {"0x075f": 0, "0x075c": 1, "0x0770": 1, "0x0772": 3, "0x000e": 8,
            "0x00b5": 1, "0x006d": 11}
    warp = {**play, "0x06d6": 4, "0x071a": 11, "0x071c": 0}
    return dict(
        schema_version=2, branch_frame=BRANCH, end_frame=END, trials=trials,
        milestones=[dict(id="warp4", kind="diagnostic", start_frame=3710, end_frame=END, when=warp),
                    dict(id="left_return", kind="diagnostic", start_frame=3710, end_frame=END,
                         when={**warp, "0x00ce": 128, "0x001d": 0, "0x0057": {"min": 216, "max": 255}})],
        trace_windows=[dict(start_frame=first, end_frame=last) for first, last in
                       ((3668, 3678), (3698, 3702), (3715, 3736), (END, END))],
        references={}, continuations=[],
        limits=dict(max_episodes=len(trials)+1, max_emulated_frames=BRANCH+(len(trials)+2)*(END-BRANCH)),
    )


def main():
    assert digest(MOVIE) == SHA256
    config = OUT / "drop.json"
    config.write_text(json.dumps(plan(), indent=2) + "\n")
    subprocess.run([
        sys.executable, "scripts/try_inputs_v2.py", "--movie", str(MOVIE),
        "--config", str(config), "--out", str(OUT / "drop-001"), "--timeout", "240",
    ], cwd=ROOT, check=True)


if __name__ == "__main__":
    main()
