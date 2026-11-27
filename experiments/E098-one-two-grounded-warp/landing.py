#!/usr/bin/env python3
"""Test whether Mario can reach warp activation while standing on the middle pipe."""

import argparse
from hashlib import sha256
from itertools import product
import json
import subprocess
import sys

from separation import BOTH, NEUTRAL, OUT, PLAY, RIGHT_B, ROOT, encode


END = 3758
STOCK_MOVIE = OUT / "stock-001/candidates/f3597-r2-f3610h2.fm2"
STOCK_SHA256 = "257d8cd34e182b844604b958c4fb3ea64004c21048ed5764d9aac97255468fad"
BOOST_MOVIE = OUT / "boost-001/candidates/boost.fm2"
BOOST_SHA256 = "6930215378e8ea770f8026eb5ecfa7e9ba651f60cba8a3ad8922d7d4408a5b96"


def plan(boost=False):
    trials = []
    seen = set()
    if boost:
        branch = 3666
        launches, holds = range(3667, 3672), (0, 1, 2, 3, 4, 6, 8)
        brakes = (None, *range(3710, 3722))
    else:
        branch = 3667
        launches, holds = range(3668, 3674), range(9)
        brakes = (None, 3712, 3714, 3716, 3718, 3720)
    for launch, hold, coast, brake in product(launches, holds, (False, True), brakes):
        pads = dict.fromkeys(range(branch + 1, END + 1), RIGHT_B)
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
        schema_version=2, branch_frame=branch, end_frame=END, trials=trials,
        milestones=[dict(id=label, kind="diagnostic", start_frame=3700, end_frame=END, when=when)
                    for label, when in (("warp4", warp), ("grounded_warp", grounded_warp),
                                        ("left_return", left_return))],
        trace_windows=[dict(start_frame=start, end_frame=end)
                       for start, end in ((3708, 3733), (3740, 3740), (END, END))],
        references={}, continuations=[],
        limits=dict(max_episodes=len(trials) + 1,
                    max_emulated_frames=branch + (len(trials) + 2) * (END - branch)),
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--boost", action="store_true")
    args = parser.parse_args()
    movie, digest = (BOOST_MOVIE, BOOST_SHA256) if args.boost else (STOCK_MOVIE, STOCK_SHA256)
    assert sha256(movie.read_bytes()).hexdigest() == digest
    label = "landing-boost" if args.boost else "landing"
    config = OUT / f"{label}.json"
    config.write_text(json.dumps(plan(args.boost), indent=2) + "\n")
    subprocess.run([
        sys.executable, "scripts/try_inputs_v2.py", "--movie", str(movie),
        "--config", str(config), "--out", str(OUT / f"{label}-001"), "--timeout", "240",
    ], cwd=ROOT, check=True)


if __name__ == "__main__":
    main()
