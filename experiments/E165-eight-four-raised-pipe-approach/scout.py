#!/usr/bin/env python3
"""Test controller inputs from two recorded SMB1 raised-pipe footholds."""

import argparse
import csv
from hashlib import file_digest
from itertools import groupby, product
import json
from pathlib import Path
import subprocess
import sys
import tempfile


ROOT = Path(__file__).resolve().parents[2]
LOCAL = ROOT / "local/experiments"
OUT = LOCAL / "E165"
BRANCH, DEADLINE, END = 16163, 16183, 16420
N, R, L, LR = "........", "R.......", ".L......", "RL......"
RB, D, RBD = "R.....B.", "..D.....", "R.D...B."
ROOM = {"0x075f": 7, "0x075c": 3, "0x0770": 1, "0x0772": 3,
        "0x074e": 3, "0x0750": 101, "0x0751": 12, "0x00b5": 1}

SEEDS = {
    "forward": (
        "1482e764d02068c4a121d7d6970861cad4fc2099c61d3c63d635a5fd34b80c3c",
        "5560b3b57aa963c11f054a01b77424a8a5e892070f07c02971fb2c757ef8370c",
        16, 152, 1,
    ),
    "reverse": (
        "3573a47c1c13842bb5422fed2874602feb7ee2a331e531fa03c53ba2da4ea102",
        "2443d6cd25140eadd6600019e296d8e2e4ab365eba1268bf7fe3af153138c12a",
        0, 136, 2,
    ),
}


def digest(path):
    with path.open("rb") as stream:
        return file_digest(stream, "sha256").hexdigest()


def seed_movie(seed):
    manifest_sha, movie_sha, fraction, force, facing = SEEDS[seed]
    folder = LOCAL / "E081" / f"elevated-{seed}-001"
    manifest, trace = folder / "run.json", folder / "trace.csv"
    assert digest(manifest) == manifest_sha
    report = json.loads(manifest.read_text())
    assert report["status"] == "complete" and digest(trace) == report["outputs_sha256"][trace.name]
    episode = f"{seed}-a27-immediate-a-h2-r1-p16183-d"
    with trace.open(newline="") as stream:
        ram = next(bytes.fromhex(row["ram_hex"]) for row in csv.DictReader(stream)
                   if row["episode_id"] == episode and int(row["frame"]) == BRANCH)
    fields = (0x0E, 0x1D, 0x6D, 0x86, 0x400, 0xCE, 0x57, 0x705, 0x700, 0x33, 0x45, 0x490)
    assert tuple(ram[key] for key in fields) == (8, 0, 9, 116, fraction, 112, 0, force, 40, facing, 1, 254)
    assert not ram[0x0D] & 128
    movie = folder / "candidates" / f"{episode}.fm2"
    assert digest(movie) == movie_sha
    return movie


def config(movie):
    original = [line.split("|")[2] for line in movie.read_text().splitlines() if line.startswith("|")]
    original = tuple(original[BRANCH:16185])
    seen = {original}
    trials = []
    preparations = (
        ("immediate", ()), ("donor", (L, L)),
        ("left-early", (L, N, N)), ("left-late", (N, L, N)),
        ("left-coast", (L, L, N, N)), ("coast", (N, N, N, N)),
        ("alternate", (LR, L, N)), ("right-coast", (R, N, N)),
    )
    for (label, prep), (direction, first), hold, pulse in product(
            preparations, zip(("n", "r", "l", "lr"), (N, R, L, LR)), range(5, 15), (D, RBD)):
        pads = [first, *prep]
        pads.extend([RB] * (DEADLINE - BRANCH - 1 - len(pads)))
        for i in range(hold):
            pads[i] = pads[i][:-1] + "A"
        pads.extend((pulse, D, D))
        history = tuple(pads)
        if history in seen:
            continue
        seen.add(history)
        edits = []
        for buttons, group in groupby(enumerate(pads, BRANCH + 1), key=lambda row: row[1]):
            frames = [frame for frame, _ in group]
            edits.append(dict(frame=frames[0], length=len(frames), buttons=buttons))
        trials.append(dict(id=f"{label}-{direction}-h{hold}-{'d' if pulse == D else 'rbd'}", edits=edits))
    assert len(trials) <= 640
    playable = {**ROOM, "0x000e": 8, "0x006d": 9}
    pipe = {**ROOM, "0x000e": 3, "0x00ce": 64, "0x006d": 9}
    fish = {**ROOM, "0x000e": 8, "0x006d": 12}
    return dict(
        schema_version=2, branch_frame=BRANCH, end_frame=END, trials=trials,
        milestones=[
            dict(id="pipe-top", kind="diagnostic", start_frame=BRANCH + 1, end_frame=DEADLINE,
                 when={**playable, "0x001d": 0, "0x00ce": 64}),
            dict(id="pipe-entry", kind="diagnostic", start_frame=BRANCH + 1, end_frame=16185, when=pipe),
            dict(id="fish-room", kind="section", start_frame=16340, end_frame=END, when=fish),
        ],
        trace_windows=[dict(start_frame=BRANCH + 1, end_frame=16185)],
        references={}, continuations=[],
        limits=dict(max_episodes=len(trials) + 1,
                    max_emulated_frames=BRANCH + (len(trials) + 2) * (END - BRANCH)),
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("seed", choices=SEEDS)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    movie = seed_movie(args.seed)
    job = config(movie)
    command = [sys.executable, "scripts/try_inputs_v2.py", "--movie", str(movie)]
    if args.check:
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "scout.json"
            path.write_text(json.dumps(job, indent=2) + "\n")
            subprocess.run([*command, "--config", str(path), "--check"], cwd=ROOT, check=True)
        return
    OUT.mkdir(parents=True, exist_ok=True)
    path = OUT / f"{args.seed}.json"
    with path.open("x") as stream:
        stream.write(json.dumps(job, indent=2) + "\n")
    subprocess.run([*command, "--config", str(path), "--out", str(OUT / f"{args.seed}-001"),
                    "--timeout", "180"], cwd=ROOT, check=True)


if __name__ == "__main__":
    main()
