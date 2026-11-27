#!/usr/bin/env python3
"""Replay the model's faster NES 4-2 starts through the first clip."""

import argparse
from itertools import groupby, product
import json
from pathlib import Path
import subprocess
import sys
import tempfile

from opening import FIRST, HERE, MOVIE, MOVIE_SHA, OUT, ROOT, digest


MODEL_FILE = HERE / "model-evidence.json"
MODEL_SHA = "debd546db8a5b0d1e8b2159d20ee7c996b710aee912a01e34f92e4cd9904e402"
END = 6845
RB = "R.....B."
ROOM = {"0x075f": 3, "0x075c": 1, "0x0770": 1, "0x0772": 3, "0x074e": 2, "0x000e": 8, "0x00b5": 1}


def spans(pads):
    edits = []
    for _, group in groupby(enumerate(sorted(pads)), key=lambda item: (item[1] - item[0], pads[item[1]])):
        frames = [f for _, f in group]
        edits.append(dict(frame=frames[0], length=len(frames), buttons=pads[frames[0]]))
    return edits


def config():
    model = json.loads(MODEL_FILE.read_text())
    stock = [row.split("|")[2] for row in MOVIE.read_text().splitlines() if row.startswith("|")]
    trials = []
    for leader, last_a, shift, cap in product(model["lead_paths"], range(6654, 6662), (-1, 0, 1), ("model", "right")):
        launch = leader["launch"]
        next_jump = 6683 + shift
        pads = dict.fromkeys(range(FIRST + 1, next_jump), RB)
        for frame, pad in enumerate(leader["inputs"], start=FIRST + 1):
            if cap == "right" and frame >= 6633 and pad == "........":
                pad = "R......."
            pads[frame] = pad
        for frame in range(launch, last_a + 1):
            pads[frame] = pads[frame][:-1] + "A"
        pads.update({f: stock[f - shift - 1] for f in range(next_jump, END + 1)})
        changed = {f: pad for f, pad in pads.items() if stock[f - 1] != pad}
        ident = f"j{launch}-last{last_a}-shift{shift+1}-{cap}"
        trials.append(dict(id=ident, edits=spans(changed)))
    assert len(trials) == len({json.dumps(trial["edits"]) for trial in trials}) == 240
    profiles = (("first-cap", 6619, 6640, {**ROOM, "0x0057": 40}),
                ("far-gap-ground", 6670, 6690, {**ROOM, "0x006d": 0, "0x0086": {"min": 196, "max": 240},
                                                 "0x00ce": 176, "0x001d": 0, "0x0057": 40}),
                ("usable-recovery", 6843, 6843, {**ROOM, "0x00ce": 112, "0x001d": 0, "0x0057": 40}))
    return dict(schema_version=2, branch_frame=FIRST, end_frame=END, trials=trials,
                milestones=[dict(id=label, kind="diagnostic", start_frame=lo, end_frame=hi, when=when)
                            for label, lo, hi, when in profiles], references={}, continuations=[],
                trace_windows=[dict(start_frame=lo, end_frame=hi) for lo, hi in
                               ((6623, 6627), (6633, 6636), (6678, 6684), (6773, 6775), (6798, 6803), (6841, END))],
                limits=dict(max_episodes=len(trials) + 1,
                            max_emulated_frames=FIRST + (len(trials) + 2) * (END - FIRST)))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    assert digest(MOVIE) == MOVIE_SHA and digest(MODEL_FILE) == MODEL_SHA
    command = [sys.executable, "scripts/try_inputs_v2.py", "--movie", str(MOVIE)]
    job = config()
    if args.check:
        with tempfile.TemporaryDirectory() as temp:
            cfg = Path(temp) / "carry.json"
            cfg.write_text(json.dumps(job, indent=2) + "\n")
            subprocess.run([*command, "--config", str(cfg), "--check"], cwd=ROOT, check=True)
        return
    cfg = OUT / "carry.json"
    with cfg.open("x") as stream:
        stream.write(json.dumps(job, indent=2) + "\n")
    subprocess.run([*command, "--config", str(cfg), "--out", str(OUT / "carry-001"), "--timeout", "180"],
                   cwd=ROOT, check=True)


if __name__ == "__main__":
    main()
