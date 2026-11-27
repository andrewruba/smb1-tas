#!/usr/bin/env python3
"""Run fixed down-entry controls at the first 1-1 bonus pipe."""
import argparse
from itertools import product
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

from beam import OUT, ROOT, R000, R000_SHA256, digest


BRANCH, LAST = 534, 655
DOWN, RIGHT_DOWN, RIGHT_JUMP, RUN = "..D.....", "R.D.....", "R......A", "R.....B."
ONE_ONE = {"0x075f": 0, "0x075c": 0, "0x0770": 1, "0x0772": 3}


def milestone(name, start, when, kind="diagnostic"):
    return dict(id=name, kind=kind, start_frame=start, end_frame=LAST, when=when)


def edit(frame, buttons, length=1):
    return dict(frame=frame, length=length, buttons=buttons)


def plan():
    trials = [
        dict(id=f"force-{label}", edits=[*(edit(f, RIGHT_JUMP) for f in frames),
                                      edit(559, RUN, 4), edit(563, DOWN)])
        for label, frames in dict(none=(), first=(536,), second=(537,), both=(536, 537),
                                  three=(536, 537, 538)).items()
    ]
    for hold, (label, mask) in product((18, 19, 20), (("down", DOWN), ("right-down", RIGHT_DOWN))):
        trials.append(dict(id=f"air-h{hold}-{label}", edits=[
            edit(550, ".......A", hold - 15), edit(563, mask),
        ]))
    assert len(trials) == 11
    return dict(schema_version=2, branch_frame=BRANCH, end_frame=LAST, trials=trials,
                milestones=[
                    milestone("pipe_entry", 552, {**ONE_ONE, "0x000e": 3, "0x074e": 1,
                                                  "0x006d": 3, "0x00ce": 112}),
                    milestone("bonus_ready", 630, {**ONE_ONE, "0x000e": 8, "0x074e": 2,
                                                   "0x0750": 165, "0x0751": 10}, "section"),
                ], references={}, continuations=[],
                trace_windows=[dict(start_frame=535, end_frame=538),
                               dict(start_frame=557, end_frame=565)],
                limits=dict(max_episodes=12, max_emulated_frames=2107))


def run(path, check=False):
    path.write_text(json.dumps(plan(), indent=2) + "\n")
    cmd = [sys.executable, "scripts/try_inputs_v2.py", "--config", str(path), "--movie", str(R000)]
    cmd.extend(["--check"] if check else ["--out", str(OUT / "pipe-001")])
    subprocess.run(cmd, cwd=ROOT, check=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    assert digest(R000) == R000_SHA256
    if parser.parse_args().check:
        with TemporaryDirectory() as directory:
            run(Path(directory) / "pipe.json", check=True)
    else:
        OUT.mkdir(parents=True, exist_ok=True)
        assert not (OUT / "pipe.json").exists()
        run(OUT / "pipe.json")
