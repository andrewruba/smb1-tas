#!/usr/bin/env python3
"""Test simultaneous directions after falling below the World 4-2 brick strip."""

from itertools import product
import json
import subprocess
import sys

from brake import RB
from steer import HERE, OUT, ROOM, ROOT, digest


MOVIE = HERE / "candidates/thin-strip-contact.fm2"
MOVIE_SHA = "61f28c7a0a506f58a5e20d22398a3811940fdb89de6262577d290c4c5953ae60"
BRANCH, END = 6962, 6979
SCREEN = range(BRANCH + 1, BRANCH + 9)
INPUTS = {"r": RB, "x": "RL....B."}


def config():
    trials = [dict(id="accelerate-" + "".join(sequence),
                   edits=[dict(frame=frame, length=1, buttons=INPUTS[key])
                          for frame, key in zip(SCREEN, sequence) if key == "x"])
              for sequence in product(INPUTS, repeat=len(SCREEN)) if "x" in sequence]
    checkpoints = (6966, 6970, END)
    return dict(schema_version=2, branch_frame=BRANCH, end_frame=END, trials=trials,
                references={}, continuations=[],
                trace_windows=[dict(start_frame=frame, end_frame=frame) for frame in checkpoints],
                milestones=[dict(id="recovered-floor", kind="diagnostic", start_frame=END, end_frame=END,
                                 when={**ROOM, "0x001d": 0, "0x00ce": 176})],
                limits=dict(max_episodes=len(trials) + 1,
                            max_emulated_frames=BRANCH + (len(trials) + 2) * (END - BRANCH)))


def main():
    assert digest(MOVIE) == MOVIE_SHA
    path = OUT / "thin-strip-acceleration.json"
    with path.open("x") as stream:
        json.dump(config(), stream, indent=2)
        stream.write("\n")
    subprocess.run([sys.executable, "scripts/try_inputs_v2.py", "--movie", str(MOVIE), "--config", str(path),
                    "--out", str(OUT / "thin-strip-acceleration-001"), "--timeout", "180"], cwd=ROOT, check=True)


if __name__ == "__main__":
    main()
