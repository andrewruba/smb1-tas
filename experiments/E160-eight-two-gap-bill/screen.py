#!/usr/bin/env python3
"""Try catching the lower Bullet Bill in the stock NES 8-2 gap."""

import argparse
from itertools import product
import json
from pathlib import Path
import subprocess
import sys
import tempfile


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(ROOT / "experiments/E149-eight-two-inner-island-support"))
from island import digest, edits, event  # noqa: E402


MOVIE = ROOT / "movies/reference/happylee-smb-warps-1715M.fm2"
MOVIE_SHA = "66f28af696f95f642ae962829d51a4d7071ee3255cf39b277c84c6f3ff6e191b"
OUT = ROOT / "local/experiments/E160"
BRANCH, END = 12317, 12405
NEUTRAL, RIGHT, RUN = "........", "R.......", "R.....B."


def schedules():
    distinct = {}
    for hold, start, length, resume in product(range(14, 26), (12323, 12328, 12334, 12340, 12344, 12348, 12351),
                                                (1, 2, 3, 4, 6), (12356, 12360)):
        pads = []
        for frame in range(BRANCH + 1, END + 1):
            if frame >= resume:
                pad = RUN
            elif start <= frame < start + length:
                pad = RIGHT
            else:
                pad = NEUTRAL
            if frame <= BRANCH + hold:
                pad = pad[:-1] + "A"
            pads.append(pad)
        distinct.setdefault(tuple(pads), f"a{hold}-r{start}n{length}-go{resume}")
    return distinct


def build():
    trials = [dict(id=name, edits=edits(pads, BRANCH)) for pads, name in schedules().items()]
    assert len(trials) == 840
    bill = event("gap-bill-bounce", 12346, 12382,
                 {"0x000f": 1, "0x0016": 51, "0x001e": 32, "0x009f": 253,
                  "0x0086": {"min": 190, "max": 211}, "0x00ce": {"min": 166, "max": 184}})
    bill["previous"] = {"0x001e": 1}
    events = [
        bill,
        event("early-stair-input", 12340, 12386,
              {"0x0086": {"min": 209, "max": 211}, "0x0057": {"min": 25, "max": 40}}),
        event("lower-foot", 12346, END,
              {"0x00ce": 192, "0x001d": 0, "0x0086": {"min": 212, "max": 223}}),
        event("lower-head-depth", 12346, END,
              {"0x00ce": {"min": 184, "max": 196}, "0x0086": {"min": 216, "max": 223}}),
    ]
    return dict(schema_version=2, branch_frame=BRANCH, end_frame=END, trials=trials,
                milestones=events,
                trace_windows=[dict(start_frame=12346, end_frame=12390)],
                references={}, continuations=[],
                limits=dict(max_episodes=len(trials) + 1,
                            max_emulated_frames=BRANCH + (len(trials) + 2) * (END - BRANCH)))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    assert digest(MOVIE) == MOVIE_SHA
    command = [sys.executable, "scripts/try_inputs_v2.py", "--movie", str(MOVIE)]
    data = json.dumps(build(), indent=2) + "\n"
    if parser.parse_args().check:
        with tempfile.TemporaryDirectory() as temp:
            config = Path(temp) / "inputs.json"
            config.write_text(data)
            subprocess.run([*command, "--config", str(config), "--check"], cwd=ROOT, check=True)
        return
    OUT.mkdir(parents=True, exist_ok=True)
    config = OUT / "gap.json"
    with config.open("x") as stream:
        stream.write(data)
    subprocess.run([*command, "--config", str(config), "--out", str(OUT / "gap-001"), "--timeout", "210"],
                   cwd=ROOT, check=True)


if __name__ == "__main__":
    main()
