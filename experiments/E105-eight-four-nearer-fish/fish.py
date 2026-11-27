#!/usr/bin/env python3
"""Bounded recorded-gamepad trials for the first 8-4 flying Cheep Cheep."""
import argparse
from hashlib import sha256
from itertools import groupby, product
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory


ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "local/experiments/E105"
MOVIE = ROOT / "movies/reference/happylee-smb-warps-1715M.fm2"
MOVIE_SHA256 = "66f28af696f95f642ae962829d51a4d7071ee3255cf39b277c84c6f3ff6e191b"
RUN, BOTH, LEFT = "R.....B.", "RL....B.", ".L....B."
ROOM = {"0x075f": 7, "0x075c": 3, "0x0770": 1, "0x0772": 3,
        "0x074e": 3, "0x000e": 8, "0x00b5": 1}
SECOND = ((), (16441,), (16442,), (16443,), (16441, 16442))
BRANCH, LAST = 16420, 16475


def edits(pads):
    for mask, group in groupby(sorted(pads), key=pads.__getitem__):
        frames = list(group)
        assert frames == list(range(frames[0], frames[-1] + 1))
        yield dict(frame=frames[0], length=len(frames), buttons=mask)


def event(name, first, last, when, kind="diagnostic"):
    return dict(id=name, kind=kind, start_frame=first, end_frame=last, when=when)


def job(branch, last, trials, milestones, windows):
    return dict(schema_version=2, branch_frame=branch, end_frame=last, trials=trials,
                milestones=milestones, references={}, continuations=[],
                trace_windows=[dict(start_frame=a, end_frame=b) for a, b in windows],
                limits=dict(max_episodes=len(trials) + 1,
                            max_emulated_frames=branch + (len(trials) + 2) * (last - branch)))


def scout():
    trials = []
    for (label, mask), start, length, pulse in product(
        (("left", LEFT), ("both", BOTH)), range(16421, 16429), range(4, 12), range(len(SECOND)),
    ):
        pads = dict.fromkeys(range(BRANCH + 1, LAST + 1), RUN)
        for frame in range(start, start + length):
            pads[frame] = mask
        for frame in SECOND[pulse]:
            pads[frame] = BOTH
        trials.append(dict(id=f"{label}-{start}-h{length}-p{pulse}", edits=list(edits(pads))))
    assert len(trials) == 640
    births = [
        event(f"birth_slot_{s}", 16436, LAST, {
            **ROOM, f"0x{0x0f + s:04x}": 1, f"0x{0x16 + s:04x}": 20,
            f"0x{0xcf + s:04x}": 248, f"0x{0xa0 + s:04x}": 251,
        })
        for s in (0, 3)
    ]
    return job(BRANCH, LAST, trials, births, ((16436, 16456), (16468, LAST)))


def run(label, config, check=False):
    assert sha256(MOVIE.read_bytes()).hexdigest() == MOVIE_SHA256
    for row in config["trials"]:
        assert row["edits"]
    cmd = [sys.executable, "scripts/try_inputs_v2.py", "--movie", str(MOVIE), "--timeout", "240"]

    def execute(path, flags):
        path.write_text(json.dumps(config, indent=2) + "\n")
        subprocess.run([*cmd, "--config", str(path), *flags], cwd=ROOT, check=True)

    if check:
        with TemporaryDirectory() as directory:
            execute(Path(directory) / "inputs.json", ["--check"])
    else:
        OUT.mkdir(parents=True, exist_ok=True)
        path = OUT / f"{label}.json"
        assert not path.exists()
        execute(path, ["--out", str(OUT / f"{label}-001")])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    run("scout", scout(), parser.parse_args().check)
