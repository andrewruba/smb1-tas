#!/usr/bin/env python3
"""Try the east side of the opening underwater pipe in stock NES 8-4."""

import argparse
from itertools import product
import json
from pathlib import Path
import subprocess
import sys
import tempfile


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / "experiments/E149-eight-two-inner-island-support"))
from island import digest, edits  # noqa: E402


MOVIE = ROOT / "movies/reference/happylee-smb-warps-1715M.fm2"
MOVIE_SHA = "66f28af696f95f642ae962829d51a4d7071ee3255cf39b277c84c6f3ff6e191b"
OUT = ROOT / "local/experiments/E161"
BRANCH, END = 16741, 16802
RIGHT, LEFT, NEUTRAL = "R.......", ".L......", "........"
WATER = {"0x075f": 7, "0x075c": 3, "0x0770": 1, "0x0772": 3, "0x074e": 0,
         "0x000e": 8, "0x006d": 0, "0x00b5": 1}


def schedules():
    distinct = {}
    for stroke, brake, length, reapproach in product((0, 16742, 16743), range(16747, 16755),
                                                     range(3, 15), (0, 16766, 16772)):
        pads = []
        for frame in range(BRANCH + 1, END + 1):
            if frame < brake or frame >= 16781:
                pad = RIGHT
            elif frame < brake + length or reapproach <= frame < reapproach + 4:
                pad = LEFT
            else:
                pad = NEUTRAL
            if frame == stroke:
                pad = pad[:-1] + "A"
            pads.append(pad)
        sequence = tuple(pads)
        distinct.setdefault(sequence, f"a{stroke}-l{brake}n{length}-s{reapproach}")
    return distinct


def event(name, when):
    return dict(id=name, kind="diagnostic", start_frame=BRANCH + 1, end_frame=END,
                when={**WATER, **when})


def build():
    trials = [dict(id=name, edits=edits(pads, BRANCH)) for pads, name in schedules().items()]
    assert len(trials) == 855
    events = [
        event("east-side-correction", {"0x0086": 78, "0x00ce": {"min": 152, "max": 191},
                                       "0x0490": 253, "0x0057": 0, "0x0785": 16}),
        event("low-east-departure", {"0x0086": {"min": 77, "max": 82},
                                     "0x00ce": {"min": 152, "max": 175}}),
    ]
    return dict(schema_version=2, branch_frame=BRANCH, end_frame=END, trials=trials,
                milestones=events, trace_windows=[dict(start_frame=16742, end_frame=16789)],
                references={}, continuations=[],
                limits=dict(max_episodes=len(trials) + 1,
                            max_emulated_frames=BRANCH + (len(trials) + 2) * (END - BRANCH)))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    assert digest(MOVIE) == MOVIE_SHA
    command = [sys.executable, "scripts/try_inputs_v2.py", "--movie", str(MOVIE)]
    data = json.dumps(build(), indent=2) + "\n"
    if parser.parse_args().check:
        with tempfile.TemporaryDirectory() as temp:
            config = Path(temp) / "inputs.json"
            config.write_text(data)
            subprocess.run([*command, "--config", str(config), "--check"], cwd=ROOT, check=True)
        return
    OUT.mkdir(parents=True, exist_ok=True)
    config = OUT / "edge.json"
    with config.open("x") as stream:
        stream.write(data)
    subprocess.run([*command, "--config", str(config), "--out", str(OUT / "edge-001"),
                    "--timeout", "210"], cwd=ROOT, check=True)


if __name__ == "__main__":
    main()
