#!/usr/bin/env python3
"""Replay interleaved controller braking at the stock NES 4-2 pipe."""

import argparse
from hashlib import sha256
from itertools import groupby, product
import json
from pathlib import Path
import subprocess
import sys
import tempfile


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
OUT = ROOT / "local/experiments/E117"
MOVIE = ROOT / "experiments/E042-top-clip-force-phase/ledge2/candidates/k2-a6983.fm2"
MOVIE_HASH = "f7beb0a28fad47d8d3f2625ca788fa08f39c65bd106bddca4c69dce2fb79d556"
ARCHIVE = ROOT / "local/experiments/E042/pipe-k2-001/candidates/c0-b7154-lr7158-d7163.fm2"
ARCHIVE_HASH = "1050b9c13898450823fb6f86d701c1f786de61c6427dae195f270964c73fb0c4"
BRANCH, END = 7109, 7241
N, R, L, RB, LB, B, LRB, DB = (
    "........", "R.......", ".L......", "R.....B.", ".L....B.", "......B.",
    "RL....B.", "..D...B.",
)
LABEL = {N: "coast", R: "right", L: "left", RB: "run", LB: "brake", B: "b"}
WITNESS = "right-run-brake-run-d7162"
SHARED = {"0x075f": 3, "0x075c": 1, "0x0770": 1, "0x0772": 3}
SOURCE_ROOM = {**SHARED, "0x074e": 2}
WARP_ROOM = {**SHARED, "0x074e": 1, "0x000e": 8, "0x0750": 47, "0x0751": 0,
             "0x006d": 0, "0x0086": 24, "0x00ce": 176}


def movie_rows(path):
    return [line.split("|") for line in path.read_text().splitlines() if line.startswith("|")]


def coast_prefix():
    frames = movie_rows(MOVIE)
    coast = {f: "R" + frames[f - 1][2][1:] for f in range(7110, 7141)}
    if ARCHIVE.exists():
        assert sha256(ARCHIVE.read_bytes()).hexdigest() == ARCHIVE_HASH
        archived = movie_rows(ARCHIVE)
        for f, row in enumerate(frames[:7152], start=1):
            row[2] = coast.get(f, row[2])
        assert frames[:7152] == archived[:7152]
    return coast


def trial(coast, first, a, b, c, down):
    pads = {**coast, **dict.fromkeys(range(7153, 7165), B),
            7153: first, 7154: a, 7155: b, 7156: c, 7157: LRB, down: DB, down + 1: DB}
    edits = []
    for _, group in groupby(enumerate(sorted(pads)), key=lambda e: (e[1] - e[0], pads[e[1]])):
        frames = [f for _, f in group]
        edits.append(dict(frame=frames[0], length=len(frames), buttons=pads[frames[0]]))
    label = "-".join(LABEL[mask] for mask in (first, a, b, c))
    return dict(id=f"{label}-d{down}", edits=edits)


def config():
    coast = coast_prefix()
    middle = (R, RB, LB, B)
    trials = [trial(coast, *args) for args in product((R, L, N), middle, middle, middle,
                                                    range(7161, 7164))]
    assert len(trials) == len({json.dumps(entry["edits"]) for entry in trials}) == 576
    assert sum(entry["id"] == WITNESS for entry in trials) == 1
    profiles = (
        ("latch", 7161, 7165, {**SOURCE_ROOM, "0x000e": 3, "0x0750": 47, "0x0751": 0}),
        ("zero-scroll-latch", 7161, 7165, {**SOURCE_ROOM, "0x000e": 3, "0x0750": 47,
                                        "0x0751": 0, "0x06ff": 0, "0x071a": 4,
                                        "0x071c": {"min": 0, "max": 192}}),
        ("wrong-destination", 7161, 7215, {**SOURCE_ROOM, "0x0750": 66, "0x0751": 8}),
        ("warp-ready", 7235, END, WARP_ROOM),
    )
    return dict(
        schema_version=2, branch_frame=BRANCH, end_frame=END, trials=trials,
        milestones=[dict(id=name, kind="diagnostic", start_frame=start,
                         end_frame=end, when=when) for name, start, end, when in profiles],
        references={}, continuations=[],
        trace_windows=[dict(start_frame=7152, end_frame=7165), dict(start_frame=7208, end_frame=END)],
        limits=dict(max_episodes=len(trials) + 1,
                    max_emulated_frames=BRANCH + (len(trials) + 2) * (END - BRANCH)),
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    assert sha256(MOVIE.read_bytes()).hexdigest() == MOVIE_HASH
    job = config()
    print(len(job["trials"]), job["limits"], flush=True)
    command = [sys.executable, "scripts/try_inputs_v2.py", "--movie", str(MOVIE)]
    if args.check:
        with tempfile.TemporaryDirectory() as tmp:
            cfg = Path(tmp) / "scout.json"
            cfg.write_text(json.dumps(job, indent=2) + "\n")
            subprocess.run([*command, "--config", str(cfg), "--check"], cwd=ROOT, check=True)
        return
    OUT.mkdir(parents=True, exist_ok=True)
    cfg = OUT / "scout-v2.json"
    with cfg.open("x") as stream:
        stream.write(json.dumps(job, indent=2) + "\n")
    subprocess.run([*command, "--config", str(cfg), "--out", str(OUT / "scout-001"),
                    "--timeout", "180"], cwd=ROOT, check=True)


if __name__ == "__main__":
    main()
