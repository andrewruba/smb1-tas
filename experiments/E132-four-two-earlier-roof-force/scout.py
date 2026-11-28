#!/usr/bin/env python3
"""Replay earlier stock NES acceleration phases through twelve roof turns."""

import argparse
from hashlib import file_digest
from itertools import groupby, product
import json
from pathlib import Path
import subprocess
import sys
import tempfile


ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "local/experiments/E132"
MOVIE = ROOT / "experiments/E123-warp-room-ground-start/candidates/earlier-high-floor.fm2"
MOVIE_SHA = "b99164e0af62427c6d02ec3a8b6f1145af6a8f111d83ff48f409f9d7e3229d75"
BRANCH, CAP, END = 7469, 7620, 7660
BRAKES = {
    7629: ((1, 1, 1, 3), (0, 1, 1, 3), (1, 1, 2, 3)),
    7630: ((2, 0, 0, 3), (0, 2, 0, 3), (0, 0, 0, 3)),
    7631: ((1, 1, 3), (1, 2, 3), (2, 1, 3)),
    7632: ((1, 1, 3), (1, 2, 3), (0, 2, 3)),
}
WARP = {"0x075f": 3, "0x075c": 1, "0x0770": 1, "0x0772": 3,
        "0x074e": 1, "0x000e": 8, "0x06d6": 6}


def phases():
    roof = {}
    for n, m in product(range(55), range(20)):
        first_floor_force = (232 - 28 * n) % 256
        if first_floor_force >= 208:
            roof_force = (first_floor_force - 208 - 224 - 28 * m) % 256
            roof.setdefault(roof_force, (n, m))
    assert len(roof) == 64
    final = {}
    for foot_force, edits in roof.items():
        final[((foot_force - 28 * 60) % 256, 10)] = edits
        before = (foot_force - 28 * 59) % 256
        if before >= 208:
            final[(before - 208, 9)] = edits
    assert len(final) == 76
    return sorted(final.items())


def compress(pads):
    edits = []
    frame = BRANCH + 1
    for pad, group in groupby(pads):
        length = sum(1 for _ in group)
        edits.append(dict(frame=frame, length=length, buttons=pad))
        frame += length
    return edits


def config():
    with MOVIE.open("rb") as stream:
        assert file_digest(stream, "sha256").hexdigest() == MOVIE_SHA
    original = [line.split("|")[2] for line in MOVIE.read_text().splitlines() if line.startswith("|")]
    cases = []
    for (force, timer), (first, second) in phases():
        prefix = original[BRANCH:CAP]
        for frame in (*range(7470, 7470 + first), *range(7542, 7542 + second)):
            index = frame - BRANCH - 1
            prefix[index] = "R" + prefix[index][1:]
        for frame in range(7561, CAP):
            prefix[frame - BRANCH - 1] = "R.....B."
        prefix[-1] = "R.....B." if timer == 10 else "......B."
        for release, openings in BRAKES.items():
            for index, opening in enumerate(openings, 1):
                brake = [("........", "R.......", ".L......", "RL......")[action] for action in opening]
                coast = ["........"] * (release - CAP - len(brake))
                turn = [".L......"] * (END - release)
                pads = [*prefix, *brake, *coast, *turn]
                name = f"p{force:03d}-t{timer:02d}-d{release}-c{index}"
                cases.append(dict(id=name, edits=compress(pads)))
    assert len(cases) == 912
    milestones = [
        dict(id="first-drop", kind="diagnostic", start_frame=7621, end_frame=7638,
             when={**WARP, "0x001d": 2, "0x00ce": 32}),
        dict(id="right-support", kind="diagnostic", start_frame=7654, end_frame=END,
             when={**WARP, "0x001d": 0, "0x00ce": 128}),
    ]
    return dict(schema_version=2, branch_frame=BRANCH, end_frame=END, trials=cases,
                milestones=milestones, references={}, continuations=[],
                trace_windows=[dict(start_frame=frame, end_frame=frame) for frame in (7560, 7596, 7620)],
                limits=dict(max_episodes=len(cases) + 1,
                            max_emulated_frames=BRANCH + (len(cases) + 2) * (END - BRANCH)))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    command = [sys.executable, "scripts/try_inputs_v2.py", "--movie", str(MOVIE)]
    job = json.dumps(config(), indent=2) + "\n"
    if args.check:
        with tempfile.TemporaryDirectory() as temporary:
            path = Path(temporary) / "phase.json"
            path.write_text(job)
            subprocess.run([*command, "--config", str(path), "--check"], cwd=ROOT, check=True)
        return
    OUT.mkdir(parents=True, exist_ok=True)
    path = OUT / "phase.json"
    with path.open("x") as stream:
        stream.write(job)
    subprocess.run([*command, "--config", str(path), "--out", str(OUT / "phase-001"),
                    "--timeout", "180"], cwd=ROOT, check=True)


if __name__ == "__main__":
    main()
