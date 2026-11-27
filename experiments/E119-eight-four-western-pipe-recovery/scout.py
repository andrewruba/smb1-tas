#!/usr/bin/env python3
"""Test early controller steering from recorded NES raised-pipe footholds."""

import argparse
import csv
from hashlib import file_digest
from itertools import groupby, product
import json
from pathlib import Path
import subprocess
import sys
import tempfile


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
LOCAL = ROOT / "local/experiments"
OUT = LOCAL / "E119"
SEEDS = json.loads((HERE / "seeds.json").read_text())
NEAR = ROOT / "experiments/E017-acceleration-physics/wall/candidates/pipe-one-sixteenth-short.fm2"
NEAR_SHA = "0d24eade017b1957a273c94f8c0c7e20fd8ccb439f06d2421016364c114d325a"
BRANCH, END = 16163, 16186
N, R, L, LR, D, RBD = "........", "R.......", ".L......", "RL......", "..D.....", "R.D...B."
DIRECTIONS = (N, R, LR, L)
ROOM = {"0x075f": 7, "0x075c": 3, "0x0770": 1, "0x0772": 3, "0x074e": 3,
        "0x0750": 101, "0x0751": 12, "0x006d": 9, "0x00b5": 1}


def digest(path):
    with path.open("rb") as stream:
        return file_digest(stream, "sha256").hexdigest()


def seed_movie(seed):
    archive, trial, x, force, cache, movie_sha = SEEDS["footholds"][seed]
    folder = LOCAL / archive
    trace = folder / "trace.csv"
    assert digest(trace) == SEEDS["archives"][archive]
    with trace.open(newline="") as stream:
        ram = next(bytes.fromhex(row["ram_hex"]) for row in csv.DictReader(stream)
                   if row["episode_id"] == trial and int(row["frame"]) == BRANCH)
    assert ram[0x6D] * 256 + ram[0x86] + ram[0x400] / 256 == x
    fields = (0xCE, 0x1D, 0x57, 0x490, 0x33, 0x45, 0x705, 0x700)
    assert tuple(ram[key] for key in fields) == (96, 0, 0, 254, 2, 1, force, cache)
    assert ram[0x0D] & 128 == 0
    movie = folder / "candidates" / f"{trial}.fm2"
    assert digest(movie) == movie_sha
    return movie


def byte(lo, hi):
    return {"min": lo, "max": hi}


def config(seed):
    controls = [line.split("|")[2] for line in NEAR.read_text().splitlines() if line.startswith("|")]
    suffix = controls[16174:16182]
    first = range(3 if seed.startswith("west") else 4)
    holds = ((1, D), (2, D), (3, D), (5, D), (6, D), (5, RBD), (6, RBD))
    trials = []
    for a, b, c, d, (hold, down) in product(first, range(4), range(4), range(2), holds):
        pads = [DIRECTIONS[i] for i in (a, b, c, d)] + [R] * 7 + suffix + [down, D, D]
        for index in range(hold):
            pads[index] = pads[index][:-1] + "A"
        ranges = []
        for buttons, group in groupby(enumerate(pads, BRANCH + 1), key=lambda item: item[1]):
            frames = [frame for frame, _ in group]
            ranges.append(dict(frame=frames[0], length=len(frames), buttons=buttons))
        pulse = "rbd" if down == RBD else "down"
        trials.append(dict(id=f"h{hold}-{a}{b}{c}{d}-{pulse}", edits=ranges))
    assert len(trials) == len({json.dumps(row["edits"]) for row in trials}) == 224 * len(first)
    play = {**ROOM, "0x000e": 8}
    profiles = (
        ("clean-16168", 16168, 16168, {**play, "0x0490": 255, "0x0057": byte(6, 40)}),
        ("pipe-top", 16170, 16182, {**play, "0x001d": 0, "0x00ce": 64, "0x0490": 255}),
        ("effective-down", 16183, 16183, {**play, "0x000b": 4, "0x00ce": 64, "0x001d": 0}),
        ("pipe-entry", 16181, END, {**ROOM, "0x000e": 3, "0x00ce": 64}),
    )
    return dict(schema_version=2, branch_frame=BRANCH, end_frame=END, trials=trials,
                milestones=[dict(id=name, kind="diagnostic", start_frame=start, end_frame=end, when=when)
                            for name, start, end, when in profiles], references={}, continuations=[],
                trace_windows=[dict(start_frame=16168, end_frame=16168),
                               dict(start_frame=16172, end_frame=16183)],
                limits=dict(max_episodes=len(trials) + 1,
                            max_emulated_frames=BRANCH + (len(trials) + 2) * (END - BRANCH)))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("seed", choices=SEEDS["footholds"])
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    assert digest(NEAR) == NEAR_SHA
    movie = seed_movie(args.seed)
    job = config(args.seed)
    command = [sys.executable, "scripts/try_inputs_v2.py", "--movie", str(movie)]
    if args.check:
        with tempfile.TemporaryDirectory() as temp:
            cfg = Path(temp) / "scout.json"
            cfg.write_text(json.dumps(job, indent=2) + "\n")
            subprocess.run([*command, "--config", str(cfg), "--check"], cwd=ROOT, check=True)
        return
    OUT.mkdir(parents=True, exist_ok=True)
    cfg = OUT / f"{args.seed}.json"
    with cfg.open("x") as stream:
        stream.write(json.dumps(job, indent=2) + "\n")
    subprocess.run([*command, "--config", str(cfg), "--out", str(OUT / f"{args.seed}-001"), "--timeout", "180"],
                   cwd=ROOT, check=True)


if __name__ == "__main__":
    main()
