#!/usr/bin/env python3
"""Replay controller-only departures from two shallow World 4-2 footholds."""

import argparse
from hashlib import sha256
from itertools import product
import json
from pathlib import Path
import subprocess
import sys
import tempfile


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
OUT = ROOT / "local/experiments/E124"
PARENT = ROOT / "experiments/E122-four-two-facing-clip-exit/candidates/leading-approach.fm2"
PARENT_SHA = "223b363be4c55106710ffeec2bab45afff6a33024615ebb2511b9e475b00011a"
SEED_HASHES = {
    "24": "d5eb1692b51e3ee251f618f5481005ac68ef13b74e1020aeefb56ea12b7a4909",
    "80": "d0cf520c0dca857de9260e22d368a37007f464ae3ca104f884914f443b5229b4",
}
BRANCH, END = 6790, 6819
DIRS = {"N": "......B.", "L": ".L....B.", "R": "R.....B.", "X": "RL....B."}
ROOM = {"0x075f": 3, "0x075c": 1, "0x0770": 1, "0x0772": 3, "0x074e": 2, "0x000e": 8, "0x00b5": 1}


def seed_movie(seed):
    base = PARENT.read_bytes()
    assert sha256(base).hexdigest() == PARENT_SHA
    pads = {6781: "......B.", 6782: "R.....B.", 6783: "R.....B.", 6787: ".L....B."}
    pads.update(dict.fromkeys(range(6788, 6791), "......B."))
    pads.update(dict.fromkeys((*range(6792, 6799), *range(6816, 6821), 6835), "R.....B."))
    if seed == "24":
        pads.update({6773: "R.....BA", 6774: ".L....BA", 6779: "......BA", 6791: "......BA"})
    else:
        pads.update({6791: "RL....BA", 6792: "R.....BA"})
    lines, frame = [], 0
    for row in base.splitlines(keepends=True):
        if row.startswith(b"|"):
            frame += 1
            if frame in pads:
                parts = row.split(b"|")
                parts[2] = pads[frame].encode()
                row = b"|".join(parts)
        lines.append(row)
    movie = b"".join(lines)
    assert sha256(movie).hexdigest() == SEED_HASHES[seed]
    return movie


def config():
    trials = []
    for prep in ("direct", "L", "X"):
        first_directions = DIRS if prep == "direct" else ("N", "L")
        for first, second, third, hold in product(first_directions, DIRS, DIRS, (1, 2, 3)):
            airborne = [DIRS[direction] for direction in (first, second, third)]
            airborne[:hold] = [pad[:-1] + "A" for pad in airborne[:hold]]
            pads = ([] if prep == "direct" else [DIRS[prep]]) + airborne
            pads.extend([DIRS["R"]] * (END - BRANCH - len(pads)))
            trials.append(dict(id=f"{prep}-{first}{second}{third}-h{hold}", edits=[
                dict(frame=frame, length=1, buttons=pad) for frame, pad in enumerate(pads, start=BRANCH + 1)]))
    assert len(trials) == 384
    floor = dict(id="stable-upper-floor", kind="diagnostic", start_frame=6806, end_frame=6815,
                 when={**ROOM, "0x001d": 0, "0x00ce": 112, "0x0057": {"min": 20, "max": 40}})
    return dict(schema_version=2, branch_frame=BRANCH, end_frame=END, references={}, continuations=[],
                milestones=[floor], trace_windows=[dict(start_frame=a, end_frame=b)
                                                   for a, b in ((6790, 6794), (6805, 6815), (6819, 6819))],
                trials=trials, limits=dict(max_episodes=385, max_emulated_frames=17984))


def run(seed, directory, checking):
    movie = directory / f"force{seed}.fm2"
    job = directory / f"force{seed}.json"
    movie.write_bytes(seed_movie(seed))
    job.write_text(json.dumps(config(), indent=2) + "\n")
    selection = ["--check"] if checking else ["--out", str(OUT / f"repro-force{seed}-001"), "--timeout", "180"]
    subprocess.run([sys.executable, "scripts/try_inputs_v2.py", "--movie", str(movie), "--config", str(job),
                    *selection], cwd=ROOT, check=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("seed", choices=SEED_HASHES)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    if args.check:
        with tempfile.TemporaryDirectory() as directory:
            run(args.seed, Path(directory), True)
    else:
        OUT.mkdir(parents=True, exist_ok=True)
        run(args.seed, OUT, False)


if __name__ == "__main__":
    main()
