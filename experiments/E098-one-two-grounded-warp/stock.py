#!/usr/bin/env python3
"""Test Mario's low-speed Left+Right hold from the original 1-2 wall pose."""

from hashlib import sha256
from itertools import product
import json
import subprocess
import sys

from separation import BOTH, END, OUT, PLAY, RIGHT_B, ROOT, encode


BRANCH = 3586
RIGHT = "R......."
MOVIE = ROOT / "movies/reference/happylee-smb-warps-1715M.fm2"
MOVIE_SHA256 = "66f28af696f95f642ae962829d51a4d7071ee3255cf39b277c84c6f3ff6e191b"


def plan():
    trials = []
    for release, right_hold in product(range(3594, 3600), range(5)):
        pads = dict.fromkeys(range(BRANCH + 1, END + 1), RIGHT_B)
        for frame in range(BRANCH + 1, release):
            pads[frame] = BOTH
        for frame in range(release, release + right_hold):
            pads[frame] = RIGHT
        label = f"f{release}-r{right_hold}"
        trials.append(dict(id=label, edits=list(encode(pads))))
        for start, length in product(range(3610, 3622), (1, 2)):
            changed = pads.copy()
            for frame in range(start, start + length):
                changed[frame] = BOTH
            trials.append(dict(id=f"{label}-f{start}h{length}", edits=list(encode(changed))))

    roof = {**PLAY, "0x006d": 11, "0x0086": {"min": 6, "max": 12},
            "0x00ce": 64, "0x001d": 0, "0x0057": 40}
    return dict(
        schema_version=2, branch_frame=BRANCH, end_frame=END, trials=trials,
        milestones=[dict(id="roof", kind="diagnostic", start_frame=3655,
                         end_frame=END, when=roof)],
        trace_windows=[dict(start_frame=start, end_frame=end)
                       for start, end in ((3599, 3604), (3635, 3635), (3659, END))],
        references={}, continuations=[],
        limits=dict(max_episodes=len(trials) + 1,
                    max_emulated_frames=BRANCH + (len(trials) + 2) * (END - BRANCH)),
    )


def main():
    assert sha256(MOVIE.read_bytes()).hexdigest() == MOVIE_SHA256
    OUT.mkdir(parents=True, exist_ok=True)
    config = OUT / "stock.json"
    config.write_text(json.dumps(plan(), indent=2) + "\n")
    subprocess.run([
        sys.executable, "scripts/try_inputs_v2.py", "--movie", str(MOVIE),
        "--config", str(config), "--out", str(OUT / "stock-001"), "--timeout", "240",
    ], cwd=ROOT, check=True)


if __name__ == "__main__":
    main()
