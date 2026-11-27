#!/usr/bin/env python3
"""Carry the earlier clip foothold through acceleration and toward the source pipe."""

import argparse
from itertools import product
import json
from pathlib import Path
import subprocess
import sys
import tempfile

from carry import RB, ROOM, spans
from opening import HERE, MOVIE, MOVIE_SHA, OUT, ROOT, digest


PARENT = HERE / "candidates/earlier-clip-floor.fm2"
PARENT_SHA = "dc5667f13f18da5fde78b7343f8b926324126cca06eba04f0979cbc6248dfdb9"
BRANCH, END = 6796, 7152
B, LB, RBA = "......B.", ".L....B.", "R.....BA"


def config():
    stock = [row.split("|")[2] for row in MOVIE.read_text().splitlines() if row.startswith("|")]
    trials = []
    for launch, prep, hold, hop, adjust in product(range(6797, 6802), range(17, 21), (1, 2, 4), (1, 2), (-1, 0, 1)):
        offset = launch - 6799 + adjust
        handoff = 6837 + offset
        pads = dict.fromkeys(range(BRANCH + 1, launch), B)
        pads.update(dict.fromkeys(range(launch, handoff), RB))
        pads.update(dict.fromkeys(range(launch, launch + hold), RBA))
        pads[launch + prep] = LB
        pads.update(dict.fromkeys(range(launch + prep + 1, launch + prep + 1 + hop), RBA))
        pads.update({f: stock[f - offset - 1] if f - offset <= END else RB for f in range(handoff, END + 1)})
        trials.append(dict(id=f"j{launch}-p{prep}-a{hold}-h{hop}-t{adjust+1}", edits=spans(pads)))
    assert len(trials) == len({json.dumps(trial["edits"]) for trial in trials}) == 360
    events = (("settled-recovery", 6843, 6843, {**ROOM, "0x00ce": 112, "0x001d": 0, "0x0057": 40}),
              ("source-approach", 7152, 7152, {**ROOM, "0x0750": 47, "0x0751": 0, "0x006d": 5,
                                               "0x0086": {"min": 40, "max": 76}, "0x0057": 40}))
    return dict(schema_version=2, branch_frame=BRANCH, end_frame=END, trials=trials,
                milestones=[dict(id=label, kind="diagnostic", start_frame=lo, end_frame=hi, when=when)
                            for label, lo, hi, when in events], references={}, continuations=[],
                trace_windows=[dict(start_frame=lo, end_frame=hi) for lo, hi in
                               ((6796, 6800), (6813, 6821), (6843, 6843), (7149, 7152))],
                limits=dict(max_episodes=len(trials) + 1,
                            max_emulated_frames=BRANCH + (len(trials) + 2) * (END - BRANCH)))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    assert digest(MOVIE) == MOVIE_SHA and digest(PARENT) == PARENT_SHA
    command = [sys.executable, "scripts/try_inputs_v2.py", "--movie", str(PARENT)]
    job = config()
    if args.check:
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "recover.json"
            path.write_text(json.dumps(job, indent=2) + "\n")
            subprocess.run([*command, "--config", str(path), "--check"], cwd=ROOT, check=True)
        return
    path = OUT / "recover.json"
    with path.open("x") as stream:
        stream.write(json.dumps(job, indent=2) + "\n")
    subprocess.run([*command, "--config", str(path), "--out", str(OUT / "recover-001"),
                    "--timeout", "180"], cwd=ROOT, check=True)


if __name__ == "__main__":
    main()
