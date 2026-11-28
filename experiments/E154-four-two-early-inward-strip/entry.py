#!/usr/bin/env python3
"""Test an earlier inward move at the second 4-2 brick strip."""

from itertools import product
import json
from pathlib import Path
import subprocess
import sys


HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "E151-four-two-second-strip-underpass"))
from underpass import B, BRANCH, LB, MOVIE, MOVIE_SHA256, RB, ROOT, digest, edits, event  # noqa: E402


OUT = ROOT / "local/experiments/E154"
START_JUMP, END = 6925, 6982
BOTH = "RL....B."


def config():
    trials = []
    for prep, hold, coast, turn, restart in product((0, 6922, 6923, 6924), (10, 11, 12),
                                                   (0, *range(6926, 6937)), range(6939, 6942), (6949, 6950)):
        pads = []
        for frame in range(BRANCH + 1, END + 1):
            if frame in (prep, turn):
                buttons = LB
            elif frame == coast or 6939 <= frame < restart:
                buttons = B
            elif 6961 <= frame <= 6964:
                buttons = BOTH
            else:
                buttons = RB
            if START_JUMP <= frame < START_JUMP + hold:
                buttons = buttons[:-1] + "A"
            pads.append(buttons)
        name = f"p{prep}-h{hold}-c{coast}-l{turn}-r{restart}"
        trials.append(dict(id=name, edits=edits(pads)))
    assert len(trials) == 864
    strip = {"0x006d": 3, "0x0086": {"min": 83, "max": 107}}
    events = [
        event("first-stop", 6936, 6944, {**strip, "0x0057": 0, "0x0785": 16, "0x0490": 254}),
        event("first-inward", 6939, 6953, {**strip, "0x0057": 0, "0x0785": 16, "0x0490": 253}),
        event("lower-ground", 6955, 6970, {"0x001d": 0, "0x00ce": 176}),
        event("last-hold", 6956, 6973, {"0x0785": 1}),
        event("live-end", END, END, {}),
    ]
    windows = ((6936, 6953), (6958, 6970), (END, END))
    return dict(schema_version=2, branch_frame=BRANCH, end_frame=END, trials=trials,
                milestones=events, references={}, continuations=[],
                trace_windows=[dict(start_frame=start, end_frame=end) for start, end in windows],
                limits=dict(max_episodes=len(trials) + 1,
                            max_emulated_frames=BRANCH + (len(trials) + 2) * (END - BRANCH)))


def main():
    assert digest(MOVIE) == MOVIE_SHA256
    OUT.mkdir(parents=True, exist_ok=True)
    path = OUT / "entry.json"
    with path.open("x") as stream:
        json.dump(config(), stream, indent=2)
        stream.write("\n")
    subprocess.run([sys.executable, "scripts/try_inputs_v2.py", "--movie", str(MOVIE),
                    "--config", str(path), "--out", str(OUT / "entry-001"), "--timeout", "240"],
                   cwd=ROOT, check=True)


if __name__ == "__main__":
    main()
