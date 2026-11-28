#!/usr/bin/env python3
"""Find a different Paratroopa contact after the direct plant-pipe jump."""

from itertools import product
import json
import subprocess
import sys

from follow import END, LIP, SEEDS, SOURCE, prefix
from transfer import BRANCH, LB, MOVIE, MOVIE_SHA256, OUT, RB, ROOT, digest, edits, event


def config():
    manifest = SOURCE / "run.json"
    assert digest(manifest) == "79f7c33fcc99676ba29314a0f3322d2d83b145910d30f5940850bc3e7531b542"
    run = json.loads(manifest.read_text())
    trials = []
    for name, episode in SEEDS.items():
        start = prefix(episode, run)
        for launch, hold, pulse in product(range(16036, 16040), range(23, 32),
                                            (0, 16049, 16054, 16059, 16064, 16069, 16073, 16077)):
            pads = list(start)
            for frame in range(LIP + 1, END + 1):
                buttons = LB if frame == pulse else RB
                if launch <= frame < launch + hold:
                    buttons = buttons[:-1] + "A"
                pads.append(buttons)
            trials.append(dict(id=f"{name}-j{launch}-a{hold}-p{pulse}", edits=edits(pads, BRANCH)))
    events = [
        event("decorative-support", 16091, 16116,
              {"0x006d": 8, "0x0086": {"min": 212, "max": 252}, "0x001d": 0, "0x00ce": 128}),
        event("later-floor", 16121, END,
              {"0x006d": 9, "0x0086": {"min": 36, "max": 65}, "0x001d": 0, "0x00ce": 176}),
        event("survived", END, END, {}),
    ]
    windows = ((16076, 16088), (16095, 16104), (16113, 16113), (16129, END))
    return dict(schema_version=2, branch_frame=BRANCH, end_frame=END, trials=trials,
                milestones=events, references={}, continuations=[],
                trace_windows=[dict(start_frame=a, end_frame=b) for a, b in windows],
                limits=dict(max_episodes=len(trials) + 1,
                            max_emulated_frames=BRANCH + (len(trials) + 2) * (END - BRANCH)))


def main():
    assert digest(MOVIE) == MOVIE_SHA256
    path = OUT / "bounce.json"
    with path.open("x") as stream:
        json.dump(config(), stream, indent=2)
        stream.write("\n")
    subprocess.run([sys.executable, "scripts/try_inputs_v2.py", "--movie", str(MOVIE),
                    "--config", str(path), "--out", str(OUT / "bounce-001"), "--timeout", "250"],
                   cwd=ROOT, check=True)


if __name__ == "__main__":
    main()
