#!/usr/bin/env python3
"""Change the landing phase on the stock NES 4-2 warp roof."""

import argparse
from itertools import product
import json
from pathlib import Path
import subprocess
import sys
import tempfile


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
OUT = ROOT / "local/experiments/E162"
sys.path.insert(0, str(ROOT / "experiments/E149-eight-two-inner-island-support"))
from island import digest, edits  # noqa: E402


MOVIE = ROOT / "experiments/E123-warp-room-ground-start/candidates/earlier-high-floor.fm2"
MOVIE_SHA = "b99164e0af62427c6d02ec3a8b6f1145af6a8f111d83ff48f409f9d7e3229d75"
BRANCH, END = 7540, 7620
RUN, HOP = "R.....B.", "R.....BA"
WARP = {"0x075f": 3, "0x075c": 1, "0x0770": 1, "0x0772": 3,
        "0x074e": 1, "0x000e": 8, "0x00b5": 1}


def build():
    trials = []
    for launch, hold in product(range(7541, 7546), range(1, 13)):
        pads = [HOP if launch <= frame < launch + hold else RUN
                for frame in range(BRANCH + 1, END + 1)]
        trials.append(dict(id=f"j{launch}-a{hold}", edits=edits(pads, BRANCH)))
    events = [
        dict(id="first-roof", kind="diagnostic", start_frame=7541, end_frame=END,
             when={**WARP, "0x00ce": 32, "0x001d": 0, "0x0057": 40}),
        dict(id="warp-control", kind="diagnostic", start_frame=7541, end_frame=END,
             when={**WARP, "0x06d6": 6}),
        dict(id="release-phase", kind="diagnostic", start_frame=END, end_frame=END,
             when={**WARP, "0x06d6": 6, "0x00ce": 32, "0x001d": 0, "0x0057": 40}),
    ]
    return dict(schema_version=2, branch_frame=BRANCH, end_frame=END, trials=trials,
                milestones=events, references={}, continuations=[],
                trace_windows=[dict(start_frame=7541, end_frame=7572),
                               dict(start_frame=7594, end_frame=7598),
                               dict(start_frame=7620, end_frame=7620)],
                limits=dict(max_episodes=len(trials) + 1,
                            max_emulated_frames=BRANCH + (len(trials) + 2) * (END - BRANCH)))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    assert digest(MOVIE) == MOVIE_SHA
    data = json.dumps(build(), indent=2) + "\n"
    command = [sys.executable, "scripts/try_inputs_v2.py", "--movie", str(MOVIE)]
    if parser.parse_args().check:
        with tempfile.TemporaryDirectory() as temp:
            cfg = Path(temp) / "inputs.json"
            cfg.write_text(data)
            subprocess.run([*command, "--config", str(cfg), "--check"], cwd=ROOT, check=True)
        return
    OUT.mkdir(parents=True, exist_ok=True)
    cfg = OUT / "scout.json"
    with cfg.open("x") as stream:
        stream.write(data)
    subprocess.run([*command, "--config", str(cfg), "--out", str(OUT / "scout-001"),
                    "--timeout", "180"], cwd=ROOT, check=True)


if __name__ == "__main__":
    main()
