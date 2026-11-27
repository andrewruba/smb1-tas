#!/usr/bin/env python3
"""Test the second Mario jump from the earlier 1-2 side-pipe support."""

from itertools import groupby, product
import json
import subprocess
import sys

from search import OUT, ROOT, digest


BRANCH, END = 3558, 3635
MOVIE = OUT / "lip-001/candidates/j3547h1.fm2"
SHA256 = "bb767130c20708561b4d16a8ece4ff8d025398ab8d8f093128433c8cdab6ee07"
RUN = "R.....B."


def plan():
    trials = []
    wall = [(0, 0), *product(range(3571, 3574), (3580, 3584))]
    for start, hold, brake, (pulse, resume) in product(range(3559, 3563), range(7, 13), (0, 3563, 3564), wall):
        pads = dict.fromkeys(range(BRANCH + 1, END + 1), RUN)
        if brake:
            for frame in range(brake, brake + 3):
                pads[frame] = ".L....B."
        if pulse:
            pads[pulse] = "RL......"
            for frame in range(pulse + 1, resume):
                pads[frame] = "........"
        for frame in range(start, start + hold):
            pads[frame] = pads[frame][:-1] + "A"
        edits = []
        for mask, group in groupby(pads, key=pads.__getitem__):
            run = list(group)
            edits.append(dict(frame=run[0], length=len(run), buttons=mask))
        trials.append(dict(id=f"j{start}h{hold}-b{brake}-p{pulse}r{resume}", edits=edits))

    play = {"0x075f": 0, "0x075c": 1, "0x0770": 1, "0x0772": 3, "0x000e": 8,
            "0x00b5": 1, "0x006d": 10}
    contact = {**play, "0x0086": {"min": 116, "max": 127}, "0x001d": 0}
    conditions = {"upper_contact": {**contact, "0x00ce": 48},
                  "lower_contact": {**contact, "0x00ce": 64},
                  "crossing": {**play, "0x0086": {"min": 128, "max": 255}}}
    return dict(
        schema_version=2, branch_frame=BRANCH, end_frame=END, trials=trials,
        milestones=[dict(id=name, kind="diagnostic", start_frame=3570, end_frame=END, when=when)
                    for name, when in conditions.items()],
        trace_windows=[dict(start_frame=first, end_frame=last) for first, last in
                       ((3568, 3586), (3600, 3602), (END, END))],
        references={}, continuations=[],
        limits=dict(max_episodes=len(trials) + 1, max_emulated_frames=BRANCH + (len(trials) + 2) * (END - BRANCH)),
    )


def main():
    assert digest(MOVIE) == SHA256
    config = OUT / "lift2.json"
    config.write_text(json.dumps(plan(), indent=2) + "\n")
    subprocess.run([
        sys.executable, "scripts/try_inputs_v2.py", "--movie", str(MOVIE),
        "--config", str(config), "--out", str(OUT / "lift2-001"), "--timeout", "240",
    ], cwd=ROOT, check=True)


if __name__ == "__main__":
    main()
