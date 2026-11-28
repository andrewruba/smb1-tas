#!/usr/bin/env python3
"""Test a one-update hop between the stock NES 8-2 low ledge and staircase."""

import argparse
from hashlib import file_digest
from itertools import combinations, groupby
import json
from pathlib import Path
import subprocess
import sys
import tempfile


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
OUT = ROOT / "local/experiments/E135"
MOVIE = ROOT / "movies/reference/happylee-smb-warps-1715M.fm2"
MOVIE_SHA = "66f28af696f95f642ae962829d51a4d7071ee3255cf39b277c84c6f3ff6e191b"
BRANCH, END = 12307, 12344
MASK = {"N": "........", "L": ".L......", "R": "R.......", "B": "RL......", "A": "R......A", "G": "R.....B."}
TRIPLETS = ("RLR", "RLN", "RLL", "RLB", "RBR", "RBN", "RBL", "RBB", "NLR", "NLN", "LLR", "RRR")
AREA = {"0x075f": 7, "0x075c": 1, "0x0770": 1, "0x0772": 3,
        "0x074e": 1, "0x000e": 8, "0x00b5": 1}


def compress(inputs, branch=BRANCH):
    edits, frame = [], branch + 1
    for control, group in groupby(inputs):
        length = sum(1 for _ in group)
        edits.append(dict(frame=frame, length=length, buttons=MASK[control]))
        frame += length
    return edits


def digest(path):
    with path.open("rb") as stream:
        return file_digest(stream, "sha256").hexdigest()


def approaches():
    yield "stock", {}
    frames = range(12308, 12318)
    for frame in frames:
        for button in ("N", "R"):
            yield f"{button}{frame}", {frame: button}
    for first, second in combinations(frames, 2):
        yield f"N{first}-{second}", {first: "N", second: "N"}


def config():
    assert digest(MOVIE) == MOVIE_SHA
    trials = []
    for name, edits in approaches():
        entry = [edits.get(frame, "L") for frame in range(12308, 12318)]
        for triplet in TRIPLETS:
            pads = [*entry, "A", *("R" * 20), *triplet, *("N" * 3)]
            assert len(pads) == END - BRANCH
            trials.append(dict(id=f"{name}-{triplet}", edits=compress(pads)))
    assert len(trials) == 792
    floor = {**AREA, "0x001d": 0, "0x00ce": 192, "0x006d": 12}
    events = [
        dict(id="first-ledge", kind="diagnostic", start_frame=12317, end_frame=12317, when=floor),
        dict(id="lower-foot", kind="diagnostic", start_frame=12339, end_frame=END,
             when={**floor, "0x0086": {"min": 212, "max": 255}}),
        dict(id="head-reachable", kind="diagnostic", start_frame=12339, end_frame=END,
             when={**floor, "0x0086": {"min": 216, "max": 255}}),
    ]
    return dict(schema_version=2, branch_frame=BRANCH, end_frame=END, trials=trials, milestones=events,
                references={}, continuations=[],
                trace_windows=[dict(start_frame=12316, end_frame=12319), dict(start_frame=12338, end_frame=END)],
                limits=dict(max_episodes=len(trials) + 1,
                            max_emulated_frames=BRANCH + (len(trials) + 2) * (END - BRANCH)))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    command = [sys.executable, "scripts/try_inputs_v2.py", "--movie", str(MOVIE)]
    data = json.dumps(config(), indent=2) + "\n"
    if args.check:
        with tempfile.TemporaryDirectory() as scratch:
            path = Path(scratch) / "scout.json"
            path.write_text(data)
            subprocess.run([*command, "--config", str(path), "--check"], cwd=ROOT, check=True)
        return
    OUT.mkdir(parents=True, exist_ok=True)
    path = OUT / "scout.json"
    with path.open("x") as stream:
        stream.write(data)
    subprocess.run([*command, "--config", str(path), "--out", str(OUT / "scout-001"),
                    "--timeout", "180"], cwd=ROOT, check=True)


if __name__ == "__main__":
    main()
