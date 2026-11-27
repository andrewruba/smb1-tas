#!/usr/bin/env python3
"""Change the first 4-2 clip jump on the measured faster opening."""

import argparse
from itertools import product
import json
from pathlib import Path
import subprocess
import sys
import tempfile

from carry import END as CARRY_END, RB, ROOM, spans
from opening import HERE, OUT, ROOT, digest


BRANCH, END = 6770, 6802
B, LB = "......B.", ".L....B."
MOVIES = {
    "right": (HERE / "candidates/faster-opening.fm2",
              "e8f7758edfea444459979fa8636e78a440494928bdc4b4d68e4ff4f3f97f12ad"),
    "model": (OUT / "carry-001/candidates/j6625-last6654-shift1-model.fm2",
              "03f902062cb3009320a1c3cc0abfd608dca28ab70f23df1034dc0f272965ea50"),
}


def byte(low, high):
    return {"min": low, "max": high}


def config():
    trials = []
    for launch, hold, coast, brake, turn, prep in product(
            range(6772, 6776), range(10, 13), range(1, 4), range(7, 10), range(6789, 6793), (False, True)):
        pads = dict.fromkeys(range(BRANCH + 1, turn), RB)
        if prep:
            pads[launch - 1] = LB
        pads.update(dict.fromkeys(range(launch, min(launch + coast, turn)), B))
        pads.update(dict.fromkeys(range(launch + coast, min(launch + coast + brake, turn)), LB))
        pads.update(dict.fromkeys(range(turn, turn + 2), LB))
        pads.update(dict.fromkeys(range(turn + 2, END + 1), B))
        for f in range(launch, launch + hold):
            pads[f] = pads[f][:-1] + "A"
        trials.append(dict(id=f"j{launch}-h{hold}-c{coast}-b{brake}-t{turn}-p{int(prep)}", edits=spans(pads)))
    assert len(trials) == len({json.dumps(trial["edits"]) for trial in trials}) == 864
    corner = {**ROOM, "0x006d": 1, "0x0086": byte(216, 229), "0x0057": 0,
              "0x0785": 16, "0x00ce": byte(116, 126)}
    floor = {**ROOM, "0x006d": 1, "0x0086": byte(222, 231), "0x00ce": 128, "0x001d": 0}
    events = (("top-contact", 6783, 6798, corner), ("clip-floor", 6794, END, floor))
    return dict(schema_version=2, branch_frame=BRANCH, end_frame=END, trials=trials,
                milestones=[dict(id=label, kind="diagnostic", start_frame=lo, end_frame=hi, when=when)
                            for label, lo, hi, when in events], references={}, continuations=[],
                trace_windows=[dict(start_frame=6797, end_frame=6801)],
                limits=dict(max_episodes=len(trials) + 1,
                            max_emulated_frames=BRANCH + (len(trials) + 2) * (END - BRANCH)))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("phase", choices=MOVIES)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    movie, expected = MOVIES[args.phase]
    assert digest(movie) == expected and END < CARRY_END
    command = [sys.executable, "scripts/try_inputs_v2.py", "--movie", str(movie)]
    job = config()
    if args.check:
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "clip.json"
            path.write_text(json.dumps(job, indent=2) + "\n")
            subprocess.run([*command, "--config", str(path), "--check"], cwd=ROOT, check=True)
        return
    path = OUT / f"clip-{args.phase}.json"
    with path.open("x") as stream:
        stream.write(json.dumps(job, indent=2) + "\n")
    subprocess.run([*command, "--config", str(path), "--out", str(OUT / f"clip-{args.phase}-001"),
                    "--timeout", "180"], cwd=ROOT, check=True)


if __name__ == "__main__":
    main()
