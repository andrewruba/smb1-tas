#!/usr/bin/env python3
"""Test whether Mario can reach warp activation while standing on the middle pipe."""

from hashlib import sha256
from itertools import product
import json
import subprocess
import sys

from separation import BOTH, NEUTRAL, OUT, PLAY, RIGHT_B, ROOT, encode


BRANCH, END = 3667, 3758
MOVIE = OUT / "stock-001/candidates/f3597-r2-f3610h2.fm2"
MOVIE_SHA256 = "257d8cd34e182b844604b958c4fb3ea64004c21048ed5764d9aac97255468fad"


def plan():
    trials = []
    seen = set()
    brakes = (None, 3712, 3714, 3716, 3718, 3720)
    for launch, hold, coast, brake in product(range(3668, 3674), range(9), (False, True), brakes):
        pads = dict.fromkeys(range(BRANCH + 1, END + 1), RIGHT_B)
        for frame in range(launch, launch + hold):
            pads[frame] = "R......A"
        if coast:
            pads[launch + hold] = "R......."
            for frame in range(launch + hold + 1, END + 1):
                pads[frame] = NEUTRAL
        if brake is not None:
            pads[brake] = BOTH
            for frame in range(brake + 1, END + 1):
                pads[frame] = ".L......"
        history = tuple(pads.values())
        if history in seen:
            continue
        seen.add(history)
        label = f"j{launch}h{hold}-c{int(coast)}-b{brake or 0}"
        trials.append(dict(id=label, edits=list(encode(pads))))

    warp = {**PLAY, "0x006d": 11, "0x06d6": 4, "0x071a": 11, "0x071c": 0}
    grounded_warp = {**warp, "0x001d": 0, "0x00ce": 128,
                     "0x0086": {"min": 92, "max": 124}}
    left_return = {**warp, "0x001d": 0, "0x00ce": 128, "0x0057": {"min": 216, "max": 255}}
    return dict(
        schema_version=2, branch_frame=BRANCH, end_frame=END, trials=trials,
        milestones=[dict(id=label, kind="diagnostic", start_frame=3700, end_frame=END, when=when)
                    for label, when in (("warp4", warp), ("grounded_warp", grounded_warp),
                                        ("left_return", left_return))],
        trace_windows=[dict(start_frame=start, end_frame=end)
                       for start, end in ((3708, 3733), (3740, 3740), (END, END))],
        references={}, continuations=[],
        limits=dict(max_episodes=len(trials) + 1,
                    max_emulated_frames=BRANCH + (len(trials) + 2) * (END - BRANCH)),
    )


def main():
    assert sha256(MOVIE.read_bytes()).hexdigest() == MOVIE_SHA256
    config = OUT / "landing.json"
    config.write_text(json.dumps(plan(), indent=2) + "\n")
    subprocess.run([
        sys.executable, "scripts/try_inputs_v2.py", "--movie", str(MOVIE),
        "--config", str(config), "--out", str(OUT / "landing-001"), "--timeout", "240",
    ], cwd=ROOT, check=True)


if __name__ == "__main__":
    main()
