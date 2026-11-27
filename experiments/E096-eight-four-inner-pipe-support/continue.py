#!/usr/bin/env python3
"""Reconstruct archived 8-4 wall contacts and test controller continuations."""

import argparse
from hashlib import sha256
from itertools import product
import json
from pathlib import Path
import subprocess
import sys


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
OUT = ROOT / "local/experiments/E096"
DEFINITION = json.loads((HERE / "seeds.json").read_text())
SEEDS = DEFINITION["seeds"]
END = 16420
NONE, BOTH, RIGHT, LEFT, RUN, DOWN = "........", "RL......", "R.......", ".L......", "R.....B.", "..D....."
ROOM = {"0x075f": 7, "0x075c": 3, "0x0770": 1, "0x0772": 3, "0x074e": 3, "0x0750": 101,
        "0x0751": 12, "0x00b5": 1}

sys.path.insert(0, str(ROOT / "scripts"))
from try_inputs import BUTTONS, edited_movie, read_movie  # noqa: E402


def original_movie(seed):
    if "movie" in seed:
        raw = (ROOT / seed["movie"]).read_bytes()
    else:
        path = ROOT / DEFINITION["reference"]
        source, lines, indices, rows = read_movie(path)
        assert sha256(source).hexdigest() == DEFINITION["reference_sha256"]
        start = DEFINITION["common_frame"] + 1
        masks = bytes.fromhex(seed["masks_hex"])
        assert len(masks) == seed["pose"]["frame"] - start + 1
        edits = []
        for frame, value in enumerate(masks, start):
            assert rows[frame - 1][0] == 0
            buttons = "".join(c if value & (1 << (7 - i)) else "." for i, c in enumerate(BUTTONS))
            edits.append(dict(frame=frame, length=1, buttons=buttons))
        raw = edited_movie(lines, indices, {"edits": edits})
    assert sha256(raw).hexdigest() == seed["movie_sha256"]
    return raw


def make_trial(label, masks):
    return dict(id=label, edits=[dict(frame=frame, length=1, buttons=buttons)
                                for frame, buttons in sorted(masks.items())])


def configuration(branch):
    waits = ((1, "neutral", NONE), *((steps, name, pad) for steps, (name, pad) in product(
        (2, 3), (("neutral", NONE), ("both", BOTH), ("right", RIGHT))
    )))
    launches = {"neutral": NONE, "left": LEFT, "right": RIGHT, "both": BOTH}
    trials = []
    for (delay, prep_name, prep), (launch_name, launch), hold, restart, (down_name, down) in product(
        waits, launches.items(), (1, 3, 6), (1, 3, 5), (("d", DOWN), ("rbd", "R.D...B."))
    ):
        takeoff = branch + delay
        masks = dict.fromkeys(range(branch + 1, takeoff), prep)
        for frame in range(takeoff, 16183):
            direction = launch if frame == takeoff else RUN if frame >= takeoff + restart else NONE
            masks[frame] = direction[:-1] + ("A" if frame < takeoff + hold else ".")
        masks.update({16183: down, 16184: DOWN, 16185: DOWN})
        trials.append(make_trial(f"j{takeoff}-{prep_name}-{launch_name}-h{hold}-r{restart}-{down_name}", masks))
    for name, pad in (("neutral", NONE), ("both", BOTH), ("run", RUN)):
        masks = dict.fromkeys(range(branch + 1, 16183), pad)
        masks.update(dict.fromkeys(range(16183, 16186), DOWN))
        trials.append(make_trial(f"no-jump-{name}", masks))
    assert len(trials) == len({json.dumps(trial["edits"]) for trial in trials}) == 507

    wall = {**ROOM, "0x000e": 8, "0x006d": 9}
    events = [
        dict(id="deep_ground", kind="diagnostic", start_frame=branch + (2 if branch == 16167 else 1), end_frame=16176,
             when={**wall, "0x001d": 0, "0x00ce": 96, "0x0086": {"min": 118, "max": 128}}),
        dict(id="top_clearance", kind="diagnostic", start_frame=branch + 1, end_frame=16184,
             when={**wall, "0x00ce": {"min": 48, "max": 71}, "0x0086": {"min": 115, "max": 140}}),
        dict(id="entry", kind="diagnostic", start_frame=16179, end_frame=16190,
             when={**ROOM, "0x000e": 3, "0x006d": 9, "0x00ce": 64}),
        dict(id="fish", kind="section", start_frame=16340, end_frame=END,
             when={**ROOM, "0x000e": 8, "0x006d": 12}),
    ]
    return dict(schema_version=2, branch_frame=branch, end_frame=END, trials=trials,
                milestones=events, references={}, continuations=[], trace_windows=[
                    dict(start_frame=branch + 1, end_frame=16177),
                    dict(start_frame=16181, end_frame=16185),
                ], limits=dict(max_episodes=len(trials) + 1,
                               max_emulated_frames=branch + (len(trials) + 2) * (END - branch)))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("seed", choices=SEEDS, nargs="?")
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    if not args.check and args.seed is None:
        parser.error("Choose a saved controller prefix for this batch")
    for label in (args.seed,) if args.seed else SEEDS:
        seed = SEEDS[label]
        raw = original_movie(seed)
        job = configuration(seed["pose"]["frame"])
        print(label, job["limits"], flush=True)
        if args.check:
            continue
        OUT.mkdir(parents=True, exist_ok=True)
        movie = OUT / f"{label}.fm2"
        with movie.open("xb") as stream:
            stream.write(raw)
        path = OUT / f"continue-{label}.json"
        with path.open("x") as stream:
            stream.write(json.dumps(job, indent=2) + "\n")
        subprocess.run([sys.executable, "scripts/try_inputs_v2.py", "--movie", str(movie),
                        "--config", str(path), "--out", str(OUT / f"continue-{label}-001")],
                       cwd=ROOT, check=True)


if __name__ == "__main__":
    main()
