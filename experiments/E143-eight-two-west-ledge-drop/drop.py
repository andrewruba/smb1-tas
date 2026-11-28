#!/usr/bin/env python3
"""Try a west-side drop into the isolated low ledge in NES 8-2."""

from hashlib import file_digest
from itertools import groupby, product
import json
from pathlib import Path
import subprocess
import sys


ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "local/experiments/E143"
MOVIE = ROOT / "movies/reference/happylee-smb-warps-1715M.fm2"
MOVIE_SHA = "66f28af696f95f642ae962829d51a4d7071ee3255cf39b277c84c6f3ff6e191b"
BRANCH, END = 12240, 12356
RUN, LEFT, NEUTRAL = "R.....B.", ".L......", "........"
AREA = {"0x075f": 7, "0x075c": 1, "0x0770": 1, "0x0772": 3,
        "0x074e": 1, "0x000e": 8, "0x00b5": 1, "0x006d": 12}
PROFILES = {
    "run": (0, 0, 0), "brake58": (12258, 12272, 12272), "brake62": (12262, 12276, 12276),
    "brake66": (12266, 12282, 12282), "coast58": (12258, 12272, 12290),
    "coast62": (12262, 12276, 12294),
}


def trajectory(jump, hold, prep, profile):
    first, last_left, last_neutral = profile
    inputs = dict.fromkeys(range(BRANCH + 1, END + 1), RUN)
    inputs[jump - 1] = LEFT if prep == "left" else RUN
    if first:
        inputs.update(dict.fromkeys(range(first, last_left + 1), LEFT))
        inputs.update(dict.fromkeys(range(last_left + 1, last_neutral + 1), NEUTRAL))
    for frame in range(jump, jump + hold):
        inputs[frame] = inputs[frame][:-1] + "A"
    return tuple(inputs.values())


def spans(pads):
    result, frame = [], BRANCH + 1
    for buttons, group in groupby(pads):
        length = sum(1 for _ in group)
        result.append(dict(frame=frame, length=length, buttons=buttons))
        frame += length
    return result


def config():
    trials = []
    for jump, hold, prep, label in product(range(12243, 12252), (1, 2, 3, 4, 6, 9, 12, 16),
                                           ("right", "left"), PROFILES):
        pads = trajectory(jump, hold, prep, PROFILES[label])
        trials.append(dict(id=f"j{jump}-h{hold}-{prep}-{label}", edits=spans(pads)))
    assert len(trials) == 864
    gate = {**AREA, "0x001d": 0, "0x00ce": 192}
    events = [
        dict(id="west-drop", kind="diagnostic", start_frame=12263, end_frame=12338,
             when={**AREA, "0x0086": {"min": 160, "max": 163}, "0x00ce": {"min": 172, "max": 196}}),
        dict(id="old-ledge", kind="diagnostic", start_frame=12263, end_frame=END,
             when={**gate, "0x0086": {"min": 163, "max": 190}}),
        dict(id="inside-old-ledge", kind="diagnostic", start_frame=12263, end_frame=END,
             when={**gate, "0x0086": {"min": 168, "max": 176}}),
        dict(id="stair-support", kind="diagnostic", start_frame=12280, end_frame=END,
             when={**gate, "0x0086": {"min": 212, "max": 255}}),
    ]
    return dict(schema_version=2, branch_frame=BRANCH, end_frame=END, trials=trials,
                milestones=events, references={}, continuations=[],
                trace_windows=[dict(start_frame=12277, end_frame=12328)],
                limits=dict(max_episodes=len(trials) + 1,
                            max_emulated_frames=BRANCH + (len(trials) + 2) * (END - BRANCH)))


def main():
    with MOVIE.open("rb") as stream:
        assert file_digest(stream, "sha256").hexdigest() == MOVIE_SHA
    OUT.mkdir(parents=True, exist_ok=True)
    path = OUT / "west-ledge.json"
    with path.open("x") as stream:
        json.dump(config(), stream, indent=2)
        stream.write("\n")
    subprocess.run([sys.executable, "scripts/try_inputs_v2.py", "--movie", str(MOVIE),
                    "--config", str(path), "--out", str(OUT / "west-ledge-001"), "--timeout", "240"],
                   cwd=ROOT, check=True)


if __name__ == "__main__":
    main()
