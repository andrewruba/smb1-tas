#!/usr/bin/env python3
"""Vary the second jump independently from actual World 8-1 pipe support."""

import argparse
from hashlib import sha256
from itertools import product
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

from scout import LEVEL, OUT, ROOT, RUN, edits, make_config, window


SEEDS = {
    "first": ("p8335-j8398-a12-s19", 8416, "ff2ad0b92a14362662d6fe9bcbda689a94f5f6ff92528f8bcb03132ad15d54a4"),
    "alternate": ("p8395-j8398-a12-s19", 8416, "c09fdd90eb4294aff397491843484014a8cd3fa072cda3b089227b93bfac682a"),
    "later": ("p0-j8400-a12-s19", 8418, "6f4480d0c5e8ade414047760af84143d6707a9aa2ea8641be6c7a53ecb6eae70"),
}
END = 8590


def config(branch, source):
    trials = []
    for offset, hold, coast in product(range(1, 6), (1, 4, 8, 10, 12, 16, 22, 28), (False, True)):
        takeoff = branch + offset
        rising = "......BA" if coast else "R.....BA"
        buttons = [rising if takeoff <= frame < takeoff + hold else RUN for frame in range(branch + 1, 8461)]
        if buttons != source[branch:8460]:
            trials.append(dict(id=f"j{takeoff}-a{hold}-c{int(coast)}", edits=list(edits(buttons, branch))))
    milestones = [
        dict(id="far-floor", kind="diagnostic", **window(8440, 8490),
             when={**LEVEL, "0x001d": 0, "0x006d": 5, "0x0086": {"min": 30, "max": 120},
                   "0x00ce": 128, "0x0057": 40}),
    ]
    trace_windows = [window(branch, branch + 13), window(8454, 8461), window(8490, 8490), window(END, END)]
    return make_config(branch, END, trials, milestones, trace_windows)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("seed", choices=SEEDS)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    seed, branch, expected = SEEDS[args.seed]
    parent = OUT / "pipe-001/candidates" / f"{seed}.fm2"
    movie = parent.read_bytes()
    assert sha256(movie).hexdigest() == expected
    source = [line.split(b"|")[2].decode() for line in movie.splitlines() if line.startswith(b"|")]
    data = json.dumps(config(branch, source), indent=2) + "\n"
    command = [sys.executable, "scripts/try_inputs_v2.py", "--movie", str(parent)]
    if args.check:
        with TemporaryDirectory() as directory:
            path = Path(directory) / "second.json"
            path.write_text(data)
            subprocess.run([*command, "--config", str(path), "--check"], cwd=ROOT, check=True)
        return
    path = OUT / f"second-{args.seed}.json"
    with path.open("x") as stream:
        stream.write(data)
    subprocess.run([*command, "--config", str(path), "--out", str(OUT / f"second-{args.seed}-001")], cwd=ROOT, check=True)


if __name__ == "__main__":
    main()
