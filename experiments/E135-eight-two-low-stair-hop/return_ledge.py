#!/usr/bin/env python3
"""Seek a rightward landing on the earlier stock NES 8-2 low ledge."""

from itertools import product
import json
import subprocess
import sys

from scout import AREA, MOVIE, MOVIE_SHA, OUT, ROOT, compress, digest


BRANCH, END = 12274, 12326


def config():
    assert digest(MOVIE) == MOVIE_SHA
    trials = []
    for brake, coast, turn in product(range(14), range(6), range(12308, 12325, 2)):
        pads = ("L" * brake + "N" * (13 - brake) + "B" + "N" * coast
                + "L" * (turn - 12289 - coast) + "G" * (END - turn + 1))
        assert len(pads) == END - BRANCH
        name = f"brake{brake:02d}-coast{coast}-r{turn}"
        trials.append(dict(id=name, edits=compress(pads, BRANCH)))
    assert len(trials) == len({json.dumps(t["edits"]) for t in trials}) == 756
    low = {**AREA, "0x001d": 0, "0x00ce": 192, "0x006d": 12, "0x0086": {"min": 173, "max": 190}}
    events = [
        dict(id="low", kind="diagnostic", start_frame=12312, end_frame=END, when=low),
        dict(id="east", kind="diagnostic", start_frame=12312, end_frame=END,
             when={**low, "0x0057": {"min": 1, "max": 40}}),
    ]
    return dict(schema_version=2, branch_frame=BRANCH, end_frame=END, trials=trials, milestones=events,
                references={}, continuations=[], trace_windows=[dict(start_frame=12312, end_frame=END)],
                limits=dict(max_episodes=len(trials) + 1,
                            max_emulated_frames=BRANCH + (len(trials) + 2) * (END - BRANCH)))


def main():
    path = OUT / "early-brake.json"
    with path.open("x") as stream:
        json.dump(config(), stream, indent=2)
        stream.write("\n")
    subprocess.run([sys.executable, "scripts/try_inputs_v2.py", "--movie", str(MOVIE), "--config", str(path),
                    "--out", str(OUT / "early-brake-001"), "--timeout", "180"], cwd=ROOT, check=True)


if __name__ == "__main__":
    main()
