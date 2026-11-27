#!/usr/bin/env python3
"""Select and replay Mario inputs that change camera separation at the 1-2 wall."""

from collections import defaultdict
from hashlib import sha256
from itertools import groupby, product
import json
from pathlib import Path
import subprocess
import sys


ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "experiments/E017-acceleration-physics/wall"))
from ground_model import FIELDS, step


OUT = ROOT / "local/experiments/E098"
MOVIE = ROOT / "experiments/E097-one-two-wall-release/candidates/straight-release.fm2"
MOVIE_SHA256 = "45589b0f2cd307c042a691081048770a522d4cdd65831097c7d4690da8d8acdb"
BRANCH, REOPEN, END = 3587, 3601, 3678
RIGHT_B, NEUTRAL, BOTH = "R.....B.", "........", "RL......"
SEED = dict(x256=2686 * 256 + 176, speed=3, force=8, absolute=3, facing=1,
            moving=1, running_speed=0, running_timer=10, friction_hi=0,
            friction_lo=228, max_right=40)
CAMERA = 2563
PLAY = {"0x075f": 0, "0x075c": 1, "0x0770": 1, "0x0772": 3,
        "0x000e": 8, "0x00b5": 1, "0x074e": 2}


def ranked_schedules():
    groups = defaultdict(dict)
    for schedule in product((NEUTRAL, RIGHT_B), repeat=REOPEN - BRANCH):
        state = SEED
        for mask in schedule[:-1]:
            state = step(state, mask)
            if state["speed"] <= 0:
                break
        else:
            separation = state["x256"] // 256 - CAMERA
            if not 123 <= separation <= 129:
                continue
            state = step(state, schedule[-1])
            if state["speed"] > 0:
                key = tuple(state[name] for name in FIELDS)
                groups[separation].setdefault(key, (state, schedule))

    for separation, states in sorted(groups.items()):
        advances = []
        for state, schedule in states.values():
            finish = state
            thresholds = {}
            for frame in range(REOPEN + 1, 3663):
                for speed in (11, 14):
                    if finish["speed"] >= speed:
                        thresholds.setdefault(speed, frame)
                finish = step(finish, RIGHT_B)
            advances.append((finish["x256"], schedule, thresholds))
        for rank, (x256, schedule, thresholds) in enumerate(sorted(advances, reverse=True)[:12], start=1):
            yield separation, rank, x256, schedule, thresholds


def encode(pads):
    for mask, frames in groupby(pads, key=pads.__getitem__):
        run = list(frames)
        yield dict(frame=run[0], length=len(run), buttons=mask)


def plan():
    trials = []
    example = {3591, 3593, 3596, 3598, 3600, 3601}
    control = {frame: RIGHT_B if frame in example or frame > REOPEN else NEUTRAL
               for frame in range(BRANCH + 1, END + 1)}
    trials.append(dict(id="e097-control", edits=list(encode(control))))
    ranking = []
    for separation, rank, x256, schedule, thresholds in ranked_schedules():
        label = f"sep{separation}-rank{rank}"
        base = dict.fromkeys(range(BRANCH + 1, END + 1), RIGHT_B)
        base.update(enumerate(schedule, start=BRANCH + 1))
        trials.append(dict(id=label, edits=list(encode(base))))
        ranking.append(dict(id=label, x3662=x256 / 256, acceleration_frames=thresholds))
        for speed, length in product((11, 14), (1, 2)):
            changed = base.copy()
            start = thresholds[speed]
            for frame in range(start, start + length):
                changed[frame] = BOTH
            trials.append(dict(id=f"{label}-v{speed}h{length}", edits=list(encode(changed))))

    roof = {**PLAY, "0x006d": 11, "0x0086": {"min": 6, "max": 12},
            "0x00ce": 64, "0x001d": 0, "0x0057": 40}
    config = dict(
        schema_version=2, branch_frame=BRANCH, end_frame=END, trials=trials,
        milestones=[dict(id="roof", kind="diagnostic", start_frame=3655,
                         end_frame=END, when=roof)],
        trace_windows=[dict(start_frame=start, end_frame=end)
                       for start, end in ((3599, 3604), (3635, 3635), (3659, END))],
        references={}, continuations=[],
        limits=dict(max_episodes=len(trials) + 1,
                    max_emulated_frames=BRANCH + (len(trials) + 2) * (END - BRANCH)),
    )
    return config, ranking


def main():
    assert sha256(MOVIE.read_bytes()).hexdigest() == MOVIE_SHA256
    OUT.mkdir(parents=True, exist_ok=True)
    config, ranking = plan()
    config_path = OUT / "separation.json"
    config_path.write_text(json.dumps(config, indent=2) + "\n")
    (OUT / "ranking.json").write_text(json.dumps(ranking, indent=2) + "\n")
    subprocess.run([
        sys.executable, "scripts/try_inputs_v2.py", "--movie", str(MOVIE),
        "--config", str(config_path), "--out", str(OUT / "separation-001"), "--timeout", "240",
    ], cwd=ROOT, check=True)


if __name__ == "__main__":
    main()
