#!/usr/bin/env python3
"""Test fast jumps over the first upstream pipe in stock NES World 4-2."""

import argparse
from hashlib import file_digest
from itertools import groupby
import json
from pathlib import Path
import subprocess
import sys
import tempfile


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
OUT = ROOT / "local/experiments/E136"
MOVIE = ROOT / "experiments/E130-four-two-shelf-descent/candidates/fast-far-floor.fm2"
MOVIE_SHA = "f3f6c1d6afbf1dcf2f3d26a758bab75f4c371ccfb1ae241f8bd479731f1f3552"
BRANCH, END = 7038, 7083
AREA = {"0x075f": 3, "0x075c": 1, "0x0770": 1, "0x0772": 3,
        "0x074e": 2, "0x000e": 8, "0x00b5": 1}


def digest(path):
    with path.open("rb") as stream:
        return file_digest(stream, "sha256").hexdigest()


def spans(pads, branch):
    result, frame = [], branch + 1
    for control, group in groupby(pads):
        length = sum(1 for _ in group)
        result.append(dict(frame=frame, length=length, buttons=control))
        frame += length
    return result


def config():
    assert digest(MOVIE) == MOVIE_SHA
    trials = []
    for jump in range(7039, 7048):
        for hold in (8, 11, 14, 16, 18, 20, 22, 24, 26, 30):
            for prep in (False, True) if jump > BRANCH + 1 else (False,):
                pad = ["R.....B."] * (END - BRANCH)
                if prep:
                    pad[jump - BRANCH - 2] = ".L....B."
                start = jump - BRANCH - 1
                pad[start:start + hold] = ["R.....BA"] * hold
                name = f"j{jump}-a{hold:02d}-pre{int(prep)}"
                trials.append(dict(id=name, edits=spans(pad, BRANCH)))
    assert len(trials) == 170
    pipe = {**AREA, "0x001d": 0, "0x00ce": 128, "0x006d": 4, "0x0086": {"min": 128, "max": 156}}
    events = [
        dict(id="pipe-top", kind="diagnostic", start_frame=7050, end_frame=END, when=pipe),
        dict(id="running-pipe-top", kind="diagnostic", start_frame=7050, end_frame=END,
             when={**pipe, "0x0057": 40}),
        dict(id="clear-first-pipe", kind="diagnostic", start_frame=7050, end_frame=END,
             when={**AREA, "0x006d": 4, "0x0086": {"min": 160, "max": 255}, "0x0057": 40}),
    ]
    return dict(schema_version=2, branch_frame=BRANCH, end_frame=END, trials=trials,
                milestones=events, references={}, continuations=[],
                trace_windows=[dict(start_frame=7053, end_frame=END)],
                limits=dict(max_episodes=len(trials) + 1,
                            max_emulated_frames=BRANCH + (len(trials) + 2) * (END - BRANCH)))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    command = [sys.executable, "scripts/try_inputs_v2.py", "--movie", str(MOVIE)]
    job = json.dumps(config(), indent=2) + "\n"
    if args.check:
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "near.json"
            path.write_text(job)
            subprocess.run([*command, "--config", str(path), "--check"], cwd=ROOT, check=True)
        return
    OUT.mkdir(parents=True, exist_ok=True)
    path = OUT / "near.json"
    with path.open("x") as stream:
        stream.write(job)
    subprocess.run([*command, "--config", str(path), "--out", str(OUT / "near-001"),
                    "--timeout", "180"], cwd=ROOT, check=True)


if __name__ == "__main__":
    main()
