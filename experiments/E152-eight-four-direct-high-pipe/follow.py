#!/usr/bin/env python3
"""Continue the verified plant-lip routes toward the next stock NES pipe."""

from itertools import product
import json
import subprocess
import sys

from transfer import BRANCH, MOVIE, MOVIE_SHA256, OUT, RB, ROOT, digest, edits, event


LIP, END = 16035, 16132
SOURCE = OUT / "late-001"
SEEDS = {"right68": "short-j15987-a19-p0", "left252": "short-j15985-a20-p1",
         "left52": "short-j15987-a19-p1"}
HOLDS = (1, 2, 4, 6, 8, 12, 16, 20, 25, 29, 32)


def prefix(filename, run):
    path = SOURCE / "candidates" / (filename + ".fm2")
    assert digest(path) == run["candidate_sha256"][path.name]
    pads = [line.split("|")[2] for line in path.read_text().splitlines() if line.startswith("|")]
    return pads[BRANCH:LIP]


def config():
    manifest = SOURCE / "run.json"
    assert digest(manifest) == "79f7c33fcc99676ba29314a0f3322d2d83b145910d30f5940850bc3e7531b542"
    run = json.loads(manifest.read_text())
    trials = []
    for name, episode in SEEDS.items():
        start = prefix(episode, run)
        for launch, hold, (mode, mask) in product(range(16036, 16040), HOLDS,
                                                   (("right", "R.....BA"), ("coast", ".......A"))):
            pads = start + [RB] * (END - LIP)
            for frame in range(launch, launch + hold):
                pads[frame - BRANCH - 1] = mask
            trials.append(dict(id=f"{name}-j{launch}-a{hold}-{mode}", edits=edits(pads, BRANCH)))
    events = [
        event("decorative-support", 16091, 16116,
              {"0x006d": 8, "0x0086": {"min": 212, "max": 252}, "0x001d": 0, "0x00ce": 128}),
        event("later-floor", 16121, END,
              {"0x006d": 9, "0x0086": {"min": 36, "max": 65}, "0x001d": 0, "0x00ce": 176}),
        event("survived", END, END, {}),
    ]
    windows = ((LIP, LIP + 4), (16062, 16077), (16096, 16104), (16113, 16113), (16129, END))
    return dict(schema_version=2, branch_frame=BRANCH, end_frame=END, trials=trials,
                milestones=events, references={}, continuations=[],
                trace_windows=[dict(start_frame=a, end_frame=b) for a, b in windows],
                limits=dict(max_episodes=len(trials) + 1,
                            max_emulated_frames=BRANCH + (len(trials) + 2) * (END - BRANCH)))


def main():
    assert digest(MOVIE) == MOVIE_SHA256
    path = OUT / "follow.json"
    with path.open("x") as stream:
        json.dump(config(), stream, indent=2)
        stream.write("\n")
    subprocess.run([sys.executable, "scripts/try_inputs_v2.py", "--movie", str(MOVIE),
                    "--config", str(path), "--out", str(OUT / "follow-001"), "--timeout", "220"],
                   cwd=ROOT, check=True)


if __name__ == "__main__":
    main()
