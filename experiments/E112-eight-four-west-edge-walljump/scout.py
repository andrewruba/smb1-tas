#!/usr/bin/env python3
"""Replay west-edge NES walljump inputs from recorded gamepad histories."""

import argparse
import csv
from hashlib import file_digest
from itertools import groupby, product
import json
from pathlib import Path
import subprocess
import sys


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
LOCAL = ROOT / "local" / "experiments"
OUT = LOCAL / "E112"
BRANCH, END = 16163, 16185
NEUTRAL, RIGHT, LEFT, BOTH = "........", "R.......", ".L......", "RL......"
DOWN, RIGHT_DOWN = "..D.....", "R.D...B."
ROOM = {"0x075f": 7, "0x075c": 3, "0x0770": 1, "0x0772": 3,
        "0x074e": 3, "0x0750": 101, "0x0751": 12, "0x006d": 9, "0x00b5": 1}
NEAR_MOVIE = ROOT / "experiments/E017-acceleration-physics/wall/candidates/pipe-one-sixteenth-short.fm2"
ARCHIVES = {
    "E088/wall-early-001": "fb4b8f062b1bce703b54746cfaebd9311fc332410f4463ae3c4bd9b6ff00f326",
    "E102/support-checked-001": "8c624120fd27531d5bf7f26bf08dbc13ca619d7e7ea347b1ea7b9ee6a5ac1912",
}
SUPPORTS = {
    "west48": ("E102/support-checked-001", "h23-c16146-b16158l2", 2419, 48,
               "e63d3014051e431cdfbd440c84eab9494eef0544f0d4cc259e9b26fe8443045e"),
    "west72": ("E088/wall-early-001", "j16133p64h25-b16156-near", 2419, 72,
               "c9c627a1edfa72bb14dd17f86108fb76131524c54a5ca90e53967447316c6734"),
    "west160": ("E102/support-checked-001", "h23-c16146-b16160l4", 2419, 160,
                "52dccb2b1b9ddd4be99dc97e75bdd26ef0aa84590d2063300649c726b7f082ec"),
    "lip48": ("E102/support-checked-001", "h23-c16147-b16160l3", 2419.0625, 48,
              "deb791db4cda329d1c435190e2e5869bdda53cbd26c5e5127121d53008d6ca12"),
    "lip104": ("E102/support-checked-001", "h23-c16144-b16156l1", 2419.0625, 104,
               "26956c953efe88bb856adfe42822744b1b8127cd929cae7d212631c072bec568"),
    "lip192": ("E102/support-checked-001", "h23-c16147-b16156l1", 2419.0625, 192,
               "f9b1ca78bed6806f60304aa1d87460b8d63ca5e96a07a7342ae778efb206c1c2"),
}


def digest(path):
    with path.open("rb") as stream:
        return file_digest(stream, "sha256").hexdigest()


def seed_movie(seed):
    archive, trial, x, force, movie_hash = SUPPORTS[seed]
    trace = LOCAL / archive / "trace.csv"
    assert digest(trace) == ARCHIVES[archive]
    with trace.open(newline="") as stream:
        raw = next(row["ram_hex"] for row in csv.DictReader(stream)
                   if row["episode_id"] == trial and int(row["frame"]) == BRANCH)
    ram = bytes.fromhex(raw)
    assert ram[0x6D] * 256 + ram[0x86] + ram[0x400] / 256 == x
    assert (ram[0x705], ram[0xCE], ram[0x1D], ram[0x57], ram[0x33], ram[0x45], ram[0x490]) == (
        force, 96, 0, 0, 2, 1, 254
    )
    assert ram[0x700] >= 28 and ram[0x0D] & 128 == 0
    path = LOCAL / archive / "candidates" / f"{trial}.fm2"
    assert digest(path) == movie_hash
    return path


def config():
    with NEAR_MOVIE.open() as stream:
        inputs = [line.split("|")[2] for line in stream if line.startswith("|")]
    tail = {frame: inputs[frame - 1] for frame in range(16175, 16183)}
    choices = (NEUTRAL, RIGHT, LEFT, BOTH)
    trials = []
    for hold, a, b, c, d in product(
            range(1, 7), range(4), range(4), range(2), range(2)):
        pads = dict(zip(range(16164, 16169), (LEFT, choices[a], choices[b], choices[c], choices[d])))
        pads.update(dict.fromkeys(range(16169, 16175), RIGHT))
        pads.update(tail)
        for frame in range(16164, 16164 + hold):
            pads[frame] = pads[frame][:-1] + "A"
        pads.update({16183: RIGHT_DOWN, 16184: DOWN, 16185: DOWN})
        edits = []
        for buttons, group in groupby(pads, key=pads.__getitem__):
            frames = list(group)
            edits.append(dict(frame=frames[0], length=len(frames), buttons=buttons))
        trials.append(dict(id=f"h{hold}-{a}{b}{c}{d}", edits=edits))
    assert len(trials) == 384
    play = {**ROOM, "0x000e": 8}
    profiles = (
        ("first_clear", 16164, 16164, {**play, "0x00ce": 91, "0x0490": 255,
                                     "0x0086": {"min": 112, "max": 114}}),
        ("above_side_probe", 16165, 16176, {**play, "0x00ce": {"min": 48, "max": 71},
                                          "0x0086": {"min": 115, "max": 132}}),
        ("pipe_top", 16171, 16182, {**play, "0x00ce": 64, "0x001d": 0, "0x0490": 255}),
        ("pipe_entry", 16181, END, {**ROOM, "0x000e": 3, "0x00ce": 64}),
    )
    return dict(
        schema_version=2, branch_frame=BRANCH, end_frame=END, trials=trials,
        milestones=[dict(id=name, kind="diagnostic", start_frame=start, end_frame=end, when=when)
                    for name, start, end, when in profiles],
        references={}, continuations=[],
        trace_windows=[dict(start_frame=BRANCH + 1, end_frame=END)],
        limits=dict(max_episodes=len(trials) + 1,
                    max_emulated_frames=BRANCH + (len(trials) + 2) * (END - BRANCH)),
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("seed", nargs="?", choices=SUPPORTS)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    if not args.check and args.seed is None:
        parser.error("Choose a saved foothold")
    job = config()
    for seed in (args.seed,) if args.seed else SUPPORTS:
        movie = seed_movie(seed)
        print(seed, len(job["trials"]), job["limits"], flush=True)
        if args.check:
            continue
        OUT.mkdir(parents=True, exist_ok=True)
        cfg = OUT / f"scout-{seed}.json"
        with cfg.open("x") as stream:
            stream.write(json.dumps(job, indent=2) + "\n")
        subprocess.run([sys.executable, "scripts/try_inputs_v2.py", "--movie", str(movie),
                        "--config", str(cfg), "--out", str(OUT / f"scout-{seed}-001"),
                        "--timeout", "180"], cwd=ROOT, check=True)


if __name__ == "__main__":
    main()
