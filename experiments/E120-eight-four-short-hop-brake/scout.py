#!/usr/bin/env python3
"""Check brake and hop combinations in the NES 8-4 fish room."""

import argparse
from hashlib import file_digest
from itertools import groupby, product
import json
from pathlib import Path
import subprocess
import sys
import tempfile


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
OUT = ROOT / "local/experiments/E120"
sys.path.insert(0, str(ROOT / "experiments/E084-eight-four-turn-force"))
from pilot import BRANCH, CASTLE, DEST, IDLE, LEFT, PARENT, PARENT_HASH, phase_edits  # noqa: E402


END = 16533
BRAKES = range(16490, 16494)
LB, LA, LR = ".L....B.", ".L.....A", "RL......"
PREPS = {"first": (), "left": (LEFT,), "both": (LR,), "left-left": (LEFT, LEFT),
         "both-left": (LR, LEFT), "left-both": (LEFT, LR)}


def digest(path):
    with path.open("rb") as stream:
        return file_digest(stream, "sha256").hexdigest()


def spans(pads):
    result = []
    for _, group in groupby(enumerate(sorted(pads)), key=lambda item: (item[1] - item[0], pads[item[1]])):
        frames = [frame for _, frame in group]
        result.append(dict(frame=frames[0], length=len(frames), buttons=pads[frames[0]]))
    return result


def config(brake):
    stock = [line.split("|")[2] for line in PARENT.read_text().splitlines() if line.startswith("|")]
    trials = []
    for phase, (prep, masks), hold in product(range(32), PREPS.items(), range(1, 6)):
        jump = 16502 + len(masks)
        pads = phase_edits(stock, phase)
        pads.update(dict.fromkeys(range(16490, brake), IDLE))
        pads.update(dict.fromkeys(range(brake, 16502), LEFT))
        pads.update(enumerate(masks, start=16502))
        pads.update(dict.fromkeys(range(jump, jump + hold), LA))
        pads.update(dict.fromkeys(range(jump + hold, 16524), LEFT))
        pads.update(dict.fromkeys(range(16524, END + 1), LB))
        changed = {f: pad for f, pad in pads.items() if stock[f - 1] != pad}
        trials.append(dict(id=f"p{phase:02d}-{prep}-h{hold}", edits=spans(changed)))
    assert len(trials) == len({json.dumps(trial["edits"]) for trial in trials}) == 960
    room = {**CASTLE, **DEST, "0x000e": 8, "0x006d": 13, "0x00b5": 1}
    floor = {**room, "0x00ce": 128, "0x001d": 0, "0x0490": 255}
    profiles = (("water-loaded", 16494, END, room),
                ("loaded-floor", 16524, END, floor),
                ("loaded-running-floor", 16524, END,
                 {**floor, "0x0057": {"min": 216, "max": 231}, "0x0700": {"min": 25, "max": 40}}))
    return dict(schema_version=2, branch_frame=BRANCH, end_frame=END, trials=trials,
                milestones=[dict(id=label, kind="diagnostic", start_frame=first, end_frame=last, when=when)
                            for label, first, last, when in profiles], references={}, continuations=[],
                trace_windows=[dict(start_frame=16529, end_frame=END)],
                limits=dict(max_episodes=len(trials) + 1,
                            max_emulated_frames=BRANCH + (len(trials) + 2) * (END - BRANCH)))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("brake", type=int, choices=BRAKES)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    assert digest(PARENT) == PARENT_HASH
    job = config(args.brake)
    command = [sys.executable, "scripts/try_inputs_v2.py", "--movie", str(PARENT)]
    if args.check:
        with tempfile.TemporaryDirectory() as temp:
            cfg = Path(temp) / "scout.json"
            cfg.write_text(json.dumps(job, indent=2) + "\n")
            subprocess.run([*command, "--config", str(cfg), "--check"], cwd=ROOT, check=True)
        return
    OUT.mkdir(parents=True, exist_ok=True)
    cfg = OUT / f"brake-{args.brake}.json"
    with cfg.open("x") as stream:
        stream.write(json.dumps(job, indent=2) + "\n")
    subprocess.run([*command, "--config", str(cfg), "--out", str(OUT / f"brake-{args.brake}-001"),
                    "--timeout", "180"], cwd=ROOT, check=True)


if __name__ == "__main__":
    main()
