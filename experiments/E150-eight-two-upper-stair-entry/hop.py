#!/usr/bin/env python3
"""Scout slow descents at the west face of the stock 8-2 stair."""

from itertools import product
import json
import subprocess
import sys

from entry import BRANCH, BUTTONS, END, MOVIE, MOVIE_SHA256, OUT, ROOT, digest, edits, event


def config():
    preparations = [(0, "rb"), *product(range(12339, 12350), ("b", "lb"))]
    trials = []
    for (prep_frame, prep), jump, hold in product(preparations, range(12339, 12347), (1, 2, 3, 4, 6)):
        pads = [BUTTONS["rb"]] * (END - BRANCH)
        if prep_frame:
            pads[prep_frame - BRANCH - 1] = BUTTONS[prep]
        for frame in range(jump, jump + hold):
            index = frame - BRANCH - 1
            pads[index] = pads[index][:-1] + "A"
        name = f"p{prep_frame}-{prep}-j{jump}-a{hold}"
        trials.append(dict(id=name, edits=edits(pads, BRANCH)))
    shallow = {"0x00ce": {"min": 69, "max": 79}, "0x001d": {"min": 1, "max": 2}}
    events = [
        event("slow-near-face", 12347, 12365,
              {**shallow, "0x0086": {"min": 201, "max": 212}, "0x009f": {"min": 0, "max": 2}}),
        event("shallow-foot-stop", 12347, 12365,
              {**shallow, "0x0086": {"min": 212, "max": 217}, "0x0057": 0, "0x0785": 16}),
        event("head-depth", 12347, END,
              {"0x00ce": {"min": 64, "max": 128}, "0x0086": {"min": 216, "max": 239}}),
        event("top-support", 12347, END,
              {"0x001d": 0, "0x00ce": 48, "0x0086": {"min": 212, "max": 239}}),
    ]
    return dict(schema_version=2, branch_frame=BRANCH, end_frame=END, trials=trials,
                milestones=events, references={}, continuations=[],
                trace_windows=[dict(start_frame=12350, end_frame=12365)],
                limits=dict(max_episodes=len(trials) + 1,
                            max_emulated_frames=BRANCH + (len(trials) + 2) * (END - BRANCH)))


def main():
    assert digest(MOVIE) == MOVIE_SHA256
    OUT.mkdir(parents=True, exist_ok=True)
    path = OUT / "hop.json"
    with path.open("x") as stream:
        json.dump(config(), stream, indent=2)
        stream.write("\n")
    subprocess.run([sys.executable, "scripts/try_inputs_v2.py", "--movie", str(MOVIE),
                    "--config", str(path), "--out", str(OUT / "hop-001"), "--timeout", "210"],
                   cwd=ROOT, check=True)


if __name__ == "__main__":
    main()
