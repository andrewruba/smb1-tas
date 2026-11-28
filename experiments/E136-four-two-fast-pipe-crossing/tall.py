#!/usr/bin/env python3
"""Test the running jump from the near pipe onto the tall stock NES pipe."""

import argparse
from itertools import product
import json
from pathlib import Path
import subprocess
import sys

from near import AREA, OUT, ROOT, digest, spans


BRANCH, END = 7069, 7132
SEEDS = {"right": "j7040-a16-pre0", "left": "j7042-a14-pre1"}


def parent(seed):
    folder = OUT / "near-001"
    source = folder / "candidates" / (SEEDS[seed] + ".fm2")
    run = json.loads((folder / "run.json").read_text())
    assert digest(source) == run["candidate_sha256"][source.name]
    return source


def config():
    trials = []
    for hold, coast in product(range(1, 33), (0, 4, 12)):
        pads = []
        for age in range(END - BRANCH):
            right = "." if age < coast else "R"
            jump = "A" if age < hold else "."
            pads.append(f"{right}.....B{jump}")
        trials.append(dict(id=f"hold{hold:02d}-coast{coast:02d}", edits=spans(pads, BRANCH)))
    events = [
        dict(id="high-pipe-support", kind="diagnostic", start_frame=7094, end_frame=END,
             when={**AREA, "0x001d": 0, "0x00ce": 64, "0x006d": 4, "0x0086": {"min": 212, "max": 252}}),
        dict(id="far-brick-support", kind="diagnostic", start_frame=7094, end_frame=END,
             when={**AREA, "0x001d": 0, "0x00ce": 112, "0x006d": 5, "0x0086": {"min": 0, "max": 28}}),
        dict(id="running-past-brick", kind="diagnostic", start_frame=7094, end_frame=END,
             when={**AREA, "0x0057": 40, "0x006d": 5, "0x0086": {"min": 29, "max": 65}}),
    ]
    return dict(schema_version=2, branch_frame=BRANCH, end_frame=END, trials=trials,
                milestones=events, references={}, continuations=[],
                trace_windows=[dict(start_frame=7090, end_frame=END)],
                limits=dict(max_episodes=len(trials) + 1,
                            max_emulated_frames=BRANCH + (len(trials) + 2) * (END - BRANCH)))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("seed", choices=SEEDS)
    seed = parser.parse_args().seed
    path = OUT / f"tall-{seed}.json"
    with path.open("x") as stream:
        json.dump(config(), stream, indent=2)
        stream.write("\n")
    subprocess.run([sys.executable, "scripts/try_inputs_v2.py", "--movie", str(parent(seed)),
                    "--config", str(path), "--out", str(OUT / f"tall-{seed}-001"),
                    "--timeout", "180"], cwd=ROOT, check=True)


if __name__ == "__main__":
    main()
