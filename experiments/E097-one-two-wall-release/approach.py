#!/usr/bin/env python3
"""Time short running inputs after Mario retains speed at the 1-2 wall."""

from hashlib import sha256
from itertools import groupby, product
import json
import subprocess
import sys

from release import END, MASKS, PLAY, RIGHT_B, ROOT


BRANCH = 3589
OUT = ROOT / "local/experiments/E097"
MOVIE = OUT / "release-001/candidates/rb-rb-rb.fm2"
MOVIE_SHA256 = "45589b0f2cd307c042a691081048770a522d4cdd65831097c7d4690da8d8acdb"


def schedules():
    early = tuple(product(range(3593, 3607), (1, 2)))
    late = tuple(product(range(3605, 3617), (1, 2)))
    for pulse in sorted(set(early + late)):
        yield (pulse,)
    for first, second in product(early, late):
        if first[0] + first[1] < second[0]:
            yield first, second


def plan():
    trials = []
    for schedule in schedules():
        pads = dict.fromkeys(range(BRANCH + 1, END + 1), RIGHT_B)
        for start, length in schedule:
            for frame in range(start, start + length):
                pads[frame] = MASKS["lr"]
        edits = []
        for mask, group in groupby(pads, key=pads.__getitem__):
            frames = list(group)
            edits.append(dict(frame=frames[0], length=len(frames), buttons=mask))
        label = "-".join(f"f{start}l{length}" for start, length in schedule)
        trials.append(dict(id=label, edits=edits))

    return dict(
        schema_version=2, branch_frame=BRANCH, end_frame=END, trials=trials,
        milestones=[dict(id="roof_approach", kind="diagnostic", start_frame=END,
                         end_frame=END, when={**PLAY, "0x006d": 11, "0x00ce": 64})],
        references={}, continuations=[],
        trace_windows=[dict(start_frame=frame, end_frame=frame) for frame in (3616, 3635, END)],
        limits=dict(max_episodes=len(trials) + 1,
                    max_emulated_frames=BRANCH + (len(trials) + 2) * (END - BRANCH)),
    )


def main():
    assert sha256(MOVIE.read_bytes()).hexdigest() == MOVIE_SHA256
    config = OUT / "approach.json"
    config.write_text(json.dumps(plan(), indent=2) + "\n")
    subprocess.run([
        sys.executable, "scripts/try_inputs_v2.py", "--movie", str(MOVIE),
        "--config", str(config), "--out", str(OUT / "approach-001"), "--timeout", "240",
    ], cwd=ROOT, check=True)


if __name__ == "__main__":
    main()
