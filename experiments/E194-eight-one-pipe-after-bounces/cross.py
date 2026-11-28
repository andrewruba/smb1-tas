#!/usr/bin/env python3
"""Compare fresh running jumps from measured late 8-1 ground poses."""

import argparse
from hashlib import sha256
from itertools import product
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

from scout import LEVEL, OUT, ROOT, RUN, config, edits, window


BRANCH, END = 8896, 9160
SEEDS = {
    "early": ("b8830-a8844", "7baaeaf9e5460f08cc6a43fa279352e41d2cc1d9b556c3239bb973e67929d7d1"),
    "middle": ("b8836-a8844", "d862960c8d39c440c768dca741d762d86208be23392ce4eb2a1206d26ab4398c"),
    "late": ("b8877-a8844", "6d9d90595a4c3d067464f0e6fd1593a9500fb92dbcf892e195fd89bb043d130c"),
    "coast": ("b0-a8844", "3ff7bab1e6e98385954d6e38830148bdd5956c944b284a30b16a6cf95b5c8c83"),
}


def schedules():
    trials = []
    for launch, hold, coast in product(range(8897, 8901), (10, 12, 14, 16, 20, 24, 28, 32), (False, True)):
        aerial = "......BA" if coast else "R.....BA"
        pads = [aerial if launch <= frame < launch + hold else RUN for frame in range(BRANCH + 1, 8932)]
        trials.append(dict(id=f"j{launch}-a{hold}-c{int(coast)}", edits=list(edits(pads, BRANCH))))
    milestones = [
        dict(id="pipe-top", kind="diagnostic", **window(8907, 8945),
             when={**LEVEL, "0x006d": 9, "0x0086": {"min": 131, "max": 157}, "0x001d": 0, "0x00ce": 112}),
        dict(id="later-running", kind="diagnostic", **window(END, END),
             when={**LEVEL, "0x006d": 11, "0x0086": {"min": 184, "max": 255}, "0x0057": {"min": 32, "max": 40}}),
    ]
    return config(BRANCH, END, trials, milestones, [window(BRANCH, 8922), window(END, END)])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("seed", choices=SEEDS)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    name, expected = SEEDS[args.seed]
    movie = OUT / "scout-001/candidates" / f"{name}.fm2"
    assert sha256(movie.read_bytes()).hexdigest() == expected
    payload = json.dumps(schedules(), indent=2) + "\n"
    command = [sys.executable, "scripts/try_inputs_v2.py", "--movie", str(movie)]
    if args.check:
        with TemporaryDirectory() as directory:
            path = Path(directory) / "cross.json"
            path.write_text(payload)
            subprocess.run([*command, "--config", str(path), "--check"], cwd=ROOT, check=True)
        return
    path = OUT / f"cross-{args.seed}.json"
    with path.open("x") as stream:
        stream.write(payload)
    subprocess.run([*command, "--config", str(path), "--out", str(OUT / f"cross-{args.seed}-001")],
                   cwd=ROOT, check=True)


if __name__ == "__main__":
    main()
