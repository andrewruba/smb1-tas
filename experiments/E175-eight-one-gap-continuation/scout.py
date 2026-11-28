#!/usr/bin/env python3
"""Compare fixed running and jump inputs at the earlier warp's 8-1 gap."""

import argparse
from hashlib import sha256
from itertools import groupby, product
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory


ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "local/experiments/E175"
PARENT = ROOT / "local/experiments/E117/repaired-drop.fm2"
PARENT_SHA = "ff849dd0cefc37417535bc432fb8f1b7bcd79d65d2240f62af4e87448b6be3ac"
BRANCH, END = 8101, 11020
RUN, JUMP = "R.....B.", "R.....BA"
GAMEPLAY = {"0x075f": 7, "0x0770": 1, "0x0772": 3, "0x000e": 8, "0x00b5": 1}


def window(start, end):
    return dict(start_frame=start, end_frame=end)


def spans(replacements):
    for _, frames in groupby(enumerate(sorted(replacements)),
                             key=lambda row: (row[1] - row[0], replacements[row[1]])):
        group = [frame for _, frame in frames]
        yield dict(frame=group[0], length=len(group), buttons=replacements[group[0]])


def config():
    movie = PARENT.read_bytes()
    assert sha256(movie).hexdigest() == PARENT_SHA
    pads = [line.split(b"|")[2].decode() for line in movie.splitlines() if line.startswith(b"|")]
    later = [(0, 0, 0)]
    later.extend((start, 0, 0) for start in range(8226, 8231))
    later.extend((8227, launch, hold)
                 for launch, hold in product(range(8227, 8231), (1, 3, 6)))
    trials = []
    seen = set()
    for early, (late, launch, hold) in product((0, *range(8102, 8106)), later):
        buttons = {}
        if early:
            buttons.update(dict.fromkeys(range(early, 8113), RUN))
        if late:
            buttons.update(dict.fromkeys(range(late, 8248), RUN))
        if launch:
            buttons.update(dict.fromkeys(range(launch, launch + hold), JUMP))
        edits = tuple(sorted((frame, pad) for frame, pad in buttons.items() if pads[frame - 1] != pad))
        if edits and edits not in seen:
            seen.add(edits)
            trials.append(dict(id=f"e{early}-r{late}-j{launch}-a{hold}", edits=list(spans(dict(edits)))))

    milestones = [
        dict(id="gap-crossed", kind="diagnostic", **window(8233, 8508),
             when={**GAMEPLAY, "0x075c": 0, "0x006d": 2, "0x0086": {"min": 240, "max": 255},
                   "0x00ce": {"min": 1, "max": 176}}),
        dict(id="eight-two-ready", kind="section", **window(10500, END),
             when={**GAMEPLAY, "0x075c": 1, "0x074e": 1, "0x0750": 50, "0x0751": 2}),
    ]
    return dict(schema_version=2, branch_frame=BRANCH, end_frame=END, trials=trials,
                milestones=milestones, references={},
                continuations=[], trace_windows=[window(8101, 8112), window(8225, 8240), window(8500, 8508)],
                limits=dict(max_episodes=len(trials) + 1,
                            max_emulated_frames=BRANCH + (len(trials) + 2) * (END - BRANCH)))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    data = json.dumps(config(), indent=2) + "\n"
    command = [sys.executable, "scripts/try_inputs_v2.py", "--movie", str(PARENT)]
    if args.check:
        with TemporaryDirectory() as directory:
            path = Path(directory) / "screen.json"
            path.write_text(data)
            subprocess.run([*command, "--config", str(path), "--check"], cwd=ROOT, check=True)
        return
    OUT.mkdir(parents=True, exist_ok=True)
    path = OUT / "screen.json"
    with path.open("x") as file:
        file.write(data)
    subprocess.run([*command, "--config", str(path), "--out", str(OUT / "screen-001")], cwd=ROOT, check=True)


if __name__ == "__main__":
    main()
