#!/usr/bin/env python3
"""Cross the added Piranha using the earlier stock NES low floor."""

from itertools import product
import json
import subprocess
import sys

from bounce import BATCH_HASHES
from loads import BRANCH, MOVIE, MOVIE_SHA256, OUT, RB, ROOT, digest, edits, event


LIP, END = 16035, 16118
SEEDS = ("l16003-n1-r16008-a20", "l16005-n2-r16008-a20", "l16004-n2-r16008-a20")
SOURCE = OUT / "first-001"


def prefixes():
    path = SOURCE / "run.json"
    assert digest(path) == BATCH_HASHES["first"]
    run = json.loads(path.read_text())
    for index, name in enumerate(SEEDS):
        movie = SOURCE / "candidates" / f"{name}.fm2"
        assert digest(movie) == run["candidate_sha256"][movie.name]
        pads = [row.split("|")[2] for row in movie.read_text().splitlines() if row.startswith("|")]
        yield index, pads[BRANCH:LIP]


def config():
    trials = []
    for (index, prefix), (first, short), launch, hold in product(
            prefixes(), ((16036, 1), (16036, 2), (16037, 1)), range(16068, 16075), range(25, 33)):
        pads = prefix + [RB] * (END - LIP)
        for a_start, a_hold in ((first, short), (launch, hold)):
            for frame in range(a_start, a_start + a_hold):
                pads[frame - BRANCH - 1] = RB[:-1] + "A"
        trials.append(dict(id=f"s{index}-j{first}a{short}-k{launch}a{hold}", edits=edits(pads, BRANCH)))
    plant = {"0x006d": 8, "0x001d": 0, "0x00ce": 128, "0x0057": {"min": 25, "max": 40}}
    events = [
        event("lower-floor", 16060, 16075, {"0x00ce": 176, "0x001d": 0}),
        event("decorative-support", 16096, END, {**plant, "0x0086": {"min": 212, "max": 252}}),
        event("east-decorative-support", 16107, END, {**plant, "0x0086": {"min": 241, "max": 252}}),
    ]
    windows = ((16062, 16074), (16106, END))
    return dict(schema_version=2, branch_frame=BRANCH, end_frame=END, trials=trials,
                milestones=events, references={}, continuations=[],
                trace_windows=[dict(start_frame=a, end_frame=b) for a, b in windows],
                limits=dict(max_episodes=len(trials) + 1,
                            max_emulated_frames=BRANCH + (len(trials) + 2) * (END - BRANCH)))


def main():
    assert digest(MOVIE) == MOVIE_SHA256
    path = OUT / "overplant.json"
    with path.open("x") as stream:
        json.dump(config(), stream, indent=2)
        stream.write("\n")
    subprocess.run([sys.executable, "scripts/try_inputs_v2.py", "--movie", str(MOVIE),
                    "--config", str(path), "--out", str(OUT / "overplant-001"), "--timeout", "220"],
                   cwd=ROOT, check=True)


if __name__ == "__main__":
    main()
