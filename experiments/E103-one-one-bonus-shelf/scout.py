#!/usr/bin/env python3
"""Screen shorter and later gamepad jumps onto the 1-1 bonus-room coin shelf."""
import argparse
from hashlib import sha256
from itertools import groupby, product
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory


ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "local/experiments/E103"
MOVIE = ROOT / "movies/reference/happylee-smb-warps-1715M.fm2"
MOVIE_SHA256 = "66f28af696f95f642ae962829d51a4d7071ee3255cf39b277c84c6f3ff6e191b"
LEFT, RIGHT, RUN, BOTH, JUMP, NEUTRAL = (
    ".L......", "R.......", "R.....B.", "RL......", "R......A", "........",
)
PREP_NAMES = {RUN: "run", LEFT: "left", BOTH: "both"}
ROOM = {"0x075f": 0, "0x075c": 0, "0x0770": 1, "0x0772": 3, "0x074e": 2,
        "0x0750": 165, "0x0751": 10, "0x006d": 0, "0x00b5": 1}
PLAY = {**ROOM, "0x000e": 8}
BRANCH, END = 655, 723


def edits(pads):
    for mask, frames in groupby(sorted(pads), key=pads.__getitem__):
        frames = list(frames)
        assert frames == list(range(frames[0], frames[-1] + 1))
        yield dict(frame=frames[0], length=len(frames), buttons=mask)


def make_trial(left, coast, launch, hold, prep):
    pads = dict.fromkeys(range(BRANCH + 1, END + 1), RIGHT)
    for frame in range(BRANCH + 1, BRANCH + 1 + left):
        pads[frame] = LEFT
    if coast:
        pads[coast] = NEUTRAL
    for frame in range(690, launch):
        pads[frame] = RUN
    if launch > 690:
        pads[launch - 1] = prep
    for frame in range(launch, launch + hold):
        pads[frame] = JUMP
    return dict(id=f"l{left}-c{coast}-a{launch}h{hold}-{PREP_NAMES[prep]}", edits=list(edits(pads)))


def milestone(name, first, last, when, kind="diagnostic"):
    return dict(id=name, kind=kind, start_frame=first, end_frame=last, when=when)


def config(branch, end, trials, milestones, windows):
    return dict(
        schema_version=2, branch_frame=branch, end_frame=end, trials=trials,
        milestones=milestones, references={}, continuations=[],
        trace_windows=[dict(start_frame=first, end_frame=last) for first, last in windows],
        limits=dict(max_episodes=len(trials) + 1,
                    max_emulated_frames=branch + (len(trials) + 2) * (end - branch)),
    )


def plan():
    launches = [(690, RUN), *product((691, 692), (RUN, LEFT, BOTH)),
                *product(range(696, 703), (RUN,))]
    trials = [
        make_trial(left, coast, launch, hold, prep)
        for left, coast, (launch, prep) in product(range(1, 6), (0, 664, 675), launches)
        for hold in (range(8, 12) if launch < 696 else range(7, 12))
    ]
    assert len(trials) == len({json.dumps(row["edits"]) for row in trials}) == 945
    shelf = {**PLAY, "0x001d": 0, "0x00ce": 128, "0x0086": {"min": 52, "max": 172}}
    return config(BRANCH, END, trials, [
        milestone("first_shelf", 690, END, shelf),
    ], ((688, 690), (699, END)))


def check(job):
    assert sha256(MOVIE.read_bytes()).hexdigest() == MOVIE_SHA256
    with TemporaryDirectory() as temporary:
        path = Path(temporary) / "inputs.json"
        path.write_text(json.dumps(job, indent=2) + "\n")
        subprocess.run([
            sys.executable, "scripts/try_inputs_v2.py", "--movie", str(MOVIE),
            "--config", str(path), "--check",
        ], cwd=ROOT, check=True)


def run(name, job):
    assert sha256(MOVIE.read_bytes()).hexdigest() == MOVIE_SHA256
    OUT.mkdir(parents=True, exist_ok=True)
    path = OUT / f"{name}.json"
    with path.open("x") as stream:
        stream.write(json.dumps(job, indent=2) + "\n")
    subprocess.run([
        sys.executable, "scripts/try_inputs_v2.py", "--movie", str(MOVIE),
        "--config", str(path), "--out", str(OUT / f"{name}-001"), "--timeout", "240",
    ], cwd=ROOT, check=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    job = plan()
    if args.check:
        check(job)
    else:
        run("scout", job)


if __name__ == "__main__":
    main()
