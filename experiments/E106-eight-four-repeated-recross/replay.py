#!/usr/bin/env python3
"""Replay the selected gamepad crossings and optional turnaround jumps."""
import argparse
from itertools import groupby
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory

from model import OUT, ROOT, digest


MOVIE = ROOT / "movies/reference/happylee-smb-warps-1715M.fm2"
MOVIE_SHA = "66f28af696f95f642ae962829d51a4d7071ee3255cf39b277c84c6f3ff6e191b"
MODEL_SHA = "d2c1e87b76b44e1ea2bade497fe35625c348f166ccf94f8c3f1667e553b88811"
BRANCH, END = 16440, 16543
LEFT, LEFT_JUMP = ".L....B.", ".L....BA"
ROOM = {"0x075f": 7, "0x075c": 3, "0x0770": 1, "0x0772": 3,
        "0x000e": 8, "0x074e": 3, "0x00b5": 1, "0x006d": 13}
LOADED = {**ROOM, "0x0750": 2, "0x0751": 0}


def movie_rows(movie):
    return [line.split("|") for line in movie.read_text().splitlines() if line.startswith("|")]


def edits(pads):
    for mask, group in groupby(sorted(pads), key=pads.__getitem__):
        frames = list(group)
        assert frames == list(range(frames[0], frames[-1] + 1))
        yield dict(frame=frames[0], length=len(frames), buttons=mask)


def event(name, first, last, when, kind="diagnostic"):
    return dict(id=name, start_frame=first, end_frame=last, when=when, kind=kind)


def config(last, trials, milestones, windows):
    return dict(schema_version=2, branch_frame=BRANCH, end_frame=last,
                trials=trials, milestones=milestones, references={}, continuations=[],
                trace_windows=[dict(start_frame=a, end_frame=b) for a, b in windows],
                limits=dict(max_episodes=len(trials) + 1,
                            max_emulated_frames=BRANCH + (len(trials) + 2) * (last - BRANCH)))


def definition():
    model = OUT / "model.json"
    assert digest(model) == MODEL_SHA
    paths = json.loads(model.read_text())["selected"]
    original = movie_rows(MOVIE)
    trials = []
    for i, row in enumerate(paths, 1):
        archive = ROOT / "local/experiments/E093" / row["archive"]
        name = f"{row['trial']}.fm2"
        movie = archive / "candidates" / name
        manifest = json.loads((archive / "run.json").read_text())
        assert manifest["status"] == "complete"
        assert digest(movie) == manifest["candidate_sha256"][name]
        seed = movie_rows(movie)
        branch, crossing = row["branch_frame"], row["predicted_frame"]
        assert seed[:BRANCH] == original[:BRANCH]
        assert all(a[1] == b[1] and a[3:] == b[3:] for a, b in zip(seed, original, strict=True))
        pads = {f: seed[f - 1][2] for f in range(BRANCH + 1, branch + 1)}
        pads.update({f: mask for f, mask in enumerate(row["pads"], branch + 1)})
        assert max(pads) == crossing
        pads.update(dict.fromkeys(range(crossing + 1, END + 1), LEFT))
        for stage, offset in (("ground", None), ("third", -2), ("previous", -1), ("cross", 0), ("after", 1)):
            candidate = pads.copy()
            if offset is not None:
                frame = crossing + offset
                candidate[frame] = candidate[frame][:-1] + "A"
            trials.append(dict(id=f"m{i:02d}-{stage}", edits=list(edits(candidate))))
    assert len(trials) == 120
    return config(END, trials, [
        event("camera", 16508, 16530, {**ROOM, "0x071a": 13, "0x071c": {"min": 17, "max": 40}}),
        event("water_loaded", 16508, 16530, LOADED),
        event("running_floor", 16516, END, {**LOADED, "0x00ce": 128, "0x001d": 0,
                                          "0x0057": {"min": 216, "max": 231}}),
    ], ((16508, 16523), (16529, END)))


def run(label, job, check=False):
    assert digest(MOVIE) == MOVIE_SHA
    args = [sys.executable, "scripts/try_inputs_v2.py", "--movie", str(MOVIE), "--timeout", "240"]

    def execute(path, flags):
        with path.open("x") as stream:
            stream.write(json.dumps(job, indent=2) + "\n")
        subprocess.run([*args, "--config", str(path), *flags], cwd=ROOT, check=True)

    if check:
        with TemporaryDirectory() as temporary:
            execute(Path(temporary) / "inputs.json", ["--check"])
    else:
        execute(OUT / f"{label}.json", ["--out", str(OUT / f"{label}-001")])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    run("replay", definition(), parser.parse_args().check)
