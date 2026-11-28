#!/usr/bin/env python3
"""Retune the next stock NES jump after the successful Koopa passages."""

import argparse
from hashlib import sha256
from itertools import product
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

from scout import LEVEL, OUT, ROOT, RUN, edits, window


BRANCH, END = 8734, 9050
SEEDS = {
    "stomp": ("j8696-a3-launch", "23030f8b6e1a59d9b08215e5211dba8dc9ee829455b5d38fc0f174c0e2cf9e1b"),
    "late-landing": ("j8695-a4-stock", "fdfffce34630a6a8873625b707cbcfe1ebe65e3ad84aca7d334e9ee744b98748"),
    "bypass": ("j8696-a11-launch", "f15e8a73ae81cdc1ddcf54cc534e1de40c842eacb723a15f8bb1f2891d6b1cc8"),
}


def config(source):
    trials = []
    for launch, hold, run in product(range(8735, 8742), (1, 3, 5, 8, 12, 16, 22, 30), (False, True)):
        buttons = [(RUN if run else source[frame - 1])[:-1] + ("A" if launch <= frame < launch + hold else ".")
                   for frame in range(BRANCH + 1, 8779)]
        if buttons != source[BRANCH:8778]:
            trials.append(dict(id=f"j{launch}-a{hold}-r{int(run)}", edits=list(edits(buttons, BRANCH))))
    events = [
        dict(id="running-8900", kind="diagnostic", **window(8900, 8900),
             when={**LEVEL, "0x006d": 9, "0x0086": {"min": 88, "max": 255}, "0x0057": {"min": 32, "max": 40}}),
        dict(id="running-9050", kind="diagnostic", **window(END, END),
             when={**LEVEL, "0x006d": 10, "0x0086": {"min": 180, "max": 255}, "0x0057": {"min": 32, "max": 40}}),
    ]
    return dict(schema_version=2, branch_frame=BRANCH, end_frame=END, trials=trials,
                milestones=events, references={}, continuations=[],
                trace_windows=[window(8735, 8740), window(8898, 8901), window(END, END)],
                limits=dict(max_episodes=len(trials) + 1,
                            max_emulated_frames=BRANCH + (len(trials) + 2) * (END - BRANCH)))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("seed", choices=SEEDS)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    name, expected = SEEDS[args.seed]
    movie = OUT / "scout-002/candidates" / f"{name}.fm2"
    data = movie.read_bytes()
    assert sha256(data).hexdigest() == expected
    source = [line.split(b"|")[2].decode() for line in data.splitlines() if line.startswith(b"|")]
    payload = json.dumps(config(source), indent=2) + "\n"
    command = [sys.executable, "scripts/try_inputs_v2.py", "--movie", str(movie)]
    if args.check:
        with TemporaryDirectory() as directory:
            path = Path(directory) / "second.json"
            path.write_text(payload)
            subprocess.run([*command, "--config", str(path), "--check"], cwd=ROOT, check=True)
        return
    path = OUT / f"second-{args.seed}.json"
    with path.open("x") as stream:
        stream.write(payload)
    subprocess.run([*command, "--config", str(path), "--out", str(OUT / f"second-{args.seed}-001")],
                   cwd=ROOT, check=True)


if __name__ == "__main__":
    main()
