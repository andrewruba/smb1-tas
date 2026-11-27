#!/usr/bin/env python3
"""Retest the running handoff after E087's early wall crossing."""
import argparse
from hashlib import sha256
from itertools import product
import json
from pathlib import Path
import subprocess
import sys

from rebound import BOTH, OUT, PLAY, ROOT, RUN, encode


BRANCH, END = 3587, 3662
MOVIE = Path(__file__).with_name("candidates") / "stock-clock-early-crossing.fm2"
MOVIE_SHA256 = "c0bca3b54fccc929987932f047a6e0e51306d5c82f37c484c640c78c8fdb60a1"


def pulses():
    early = tuple(product(range(3597, 3610), (1, 2)))
    late = tuple(product(range(3607, 3617), (1, 2)))
    for pulse in sorted(set(early + late)):
        yield (pulse,)
    for first, second in product(early, late):
        if first[0] + first[1] < second[0]:
            yield first, second


def plan():
    trials = []
    for schedule in pulses():
        pads = dict.fromkeys(range(BRANCH + 1, END + 1), RUN)
        for start, length in schedule:
            for frame in range(start, start + length):
                pads[frame] = BOTH
        label = "-".join(f"f{start}l{length}" for start, length in schedule)
        trials.append(dict(id=label, edits=list(encode(pads))))
    end_play = {**PLAY, "0x006d": 11, "0x0057": 40, "0x00ce": 64,
                "0x0086": {"min": 9, "max": 255}}
    return dict(
        schema_version=2, branch_frame=BRANCH, end_frame=END, trials=trials,
        milestones=[dict(id="ahead_at_roof", kind="diagnostic", start_frame=END,
                         end_frame=END, when=end_play)],
        trace_windows=[dict(start_frame=frame, end_frame=frame)
                       for frame in (3605, 3616, 3635, END)],
        references={}, continuations=[],
        limits=dict(max_episodes=len(trials) + 1,
                    max_emulated_frames=BRANCH + (len(trials) + 2) * (END - BRANCH)),
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--run", action="store_true")
    args = parser.parse_args()
    assert sha256(MOVIE.read_bytes()).hexdigest() == MOVIE_SHA256
    config = OUT / "generated" / "retime.json"
    expected = json.dumps(plan(), indent=2) + "\n"
    if args.run:
        assert config.read_text() == expected
        subprocess.run([
            sys.executable, "scripts/try_inputs_v2.py", "--movie", str(MOVIE),
            "--config", str(config), "--out", str(OUT / "retime-001"), "--timeout", "240",
        ], cwd=ROOT, check=True)
    else:
        with config.open("x") as stream:
            stream.write(expected)


if __name__ == "__main__":
    main()
