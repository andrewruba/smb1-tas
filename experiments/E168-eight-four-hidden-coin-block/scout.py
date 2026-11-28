#!/usr/bin/env python3
"""Check controller routes to the hidden coin block in stock NES SMB1."""

import argparse
import csv
from hashlib import file_digest, sha256
from itertools import groupby, product
import json
from pathlib import Path
import subprocess
import sys
import tempfile


ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "local/experiments/E168"
PARENT = ROOT / "experiments/E044-upstream-paratroopa/recovery/candidates/jump-16090-h6.fm2"
SOURCE = ROOT / "local/experiments/E044/recovery-observed-001"
BRANCH, DEADLINE, END = 16131, 16183, 16189
RB, LB, LRB = "R.....B.", ".L....B.", "RL....B."
RBA, RBD, D = "R.....BA", "R.D...B.", "..D....."
ROOM = {"0x075f": 7, "0x075c": 3, "0x0770": 1, "0x0772": 3,
        "0x074e": 3, "0x006d": 9, "0x00b5": 1}


def digest(path):
    with path.open("rb") as stream:
        return file_digest(stream, "sha256").hexdigest()


def verify_parent():
    assert digest(PARENT) == "0b5ed75e1ef7592c3955883f1b06d2487a736ddc9fe693de20d264da10ffc538"
    observation = SOURCE / "observation.json"
    assert digest(observation) == "94913a917c4e9fd5786af4a6e9bdda824e3d175d70c0737ecfee457d3fe1266b"
    trace = SOURCE / "geometry-ram.csv"
    report = json.loads(observation.read_text())
    assert report["status"] == "complete" and digest(trace) == report["outputs_sha256"][trace.name]
    with trace.open(newline="") as stream:
        ram = next(bytes.fromhex(row["ram_hex"]) for row in csv.DictReader(stream)
                   if row["trial_id"] == PARENT.stem and int(row["frame"]) == BRANCH)
    assert sha256(ram).hexdigest() == "12587409d996d487541bd6d2ddf49a21f4183613b82641a65cd5ac0d6de6e73e"
    fields = (0x0E, 0x1D, 0x6D, 0x86, 0x400, 0xCE, 0x57, 0x705, 0x700, 0x33, 0x45, 0x490, 0x646)
    assert tuple(ram[key] for key in fields) == (8, 0, 9, 37, 16, 176, 40, 24, 40, 1, 1, 255, 95)


def config():
    original = [line.split("|")[2] for line in PARENT.read_text().splitlines() if line.startswith("|")]
    last_edit = DEADLINE + 2
    seen = {tuple(original[BRANCH:last_edit])}
    trials = []
    preparations = (("right", RB), ("left", LB), ("both", LRB))
    for launch, hold, (name, prep) in product(range(16137, 16152), range(1, 13), preparations):
        pads = dict.fromkeys(range(BRANCH + 1, DEADLINE), RB)
        pads[launch - 1] = prep
        pads.update(dict.fromkeys(range(launch, launch + hold), RBA))
        pads.update({DEADLINE: RBD, DEADLINE + 1: D, DEADLINE + 2: D})
        history = tuple(pads.values())
        if history in seen:
            continue
        seen.add(history)
        edits = []
        for buttons, group in groupby(pads.items(), key=lambda pair: pair[1]):
            frames = [frame for frame, _ in group]
            edits.append(dict(frame=frames[0], length=len(frames), buttons=buttons))
        trials.append(dict(id=f"j{launch}-h{hold}-{name}", edits=edits))
    assert len(trials) <= 540
    active = {**ROOM, "0x000e": 8}
    hidden = {**active, "0x0646": 0x23}
    ground = {**active, "0x001d": 0, "0x00ce": 112, "0x0086": {"min": 84, "max": 109}}
    pipe = {**ROOM, "0x000e": 3, "0x0750": 101, "0x0751": 12, "0x00ce": 64}
    return dict(
        schema_version=2, branch_frame=BRANCH, end_frame=END, trials=trials,
        milestones=[
            dict(id="block", kind="diagnostic", start_frame=16151, end_frame=END, when=hidden),
            dict(id="ground-112", kind="diagnostic", start_frame=16152, end_frame=END, when=ground),
            dict(id="pipe-entry", kind="diagnostic", start_frame=16164, end_frame=END, when=pipe),
        ],
        trace_windows=[dict(start_frame=16151, end_frame=END)],
        references={}, continuations=[],
        limits=dict(max_episodes=len(trials) + 1,
                    max_emulated_frames=BRANCH + (len(trials) + 2) * (END - BRANCH)),
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    verify_parent()
    job = config()
    command = [sys.executable, "scripts/try_inputs_v2.py", "--movie", str(PARENT)]
    if args.check:
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "scout.json"
            path.write_text(json.dumps(job, indent=2) + "\n")
            subprocess.run([*command, "--config", str(path), "--check"], cwd=ROOT, check=True)
        return
    OUT.mkdir(parents=True, exist_ok=True)
    path = OUT / "scout.json"
    with path.open("x") as stream:
        stream.write(json.dumps(job, indent=2) + "\n")
    subprocess.run([*command, "--config", str(path), "--out", str(OUT / "scout-001"),
                    "--timeout", "180"], cwd=ROOT, check=True)


if __name__ == "__main__":
    main()
