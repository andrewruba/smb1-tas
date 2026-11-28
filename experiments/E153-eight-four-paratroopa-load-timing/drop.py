#!/usr/bin/env python3
"""Continue to the raised pipe mouth from E153's measured footings."""

import argparse
import csv
from itertools import product
import json
import subprocess
import sys

from loads import OUT, ROOT, digest, edits, event
from wall import SOURCE, SOURCE_SHA256, SUPPORT as BRANCH, SEEDS


WALL = OUT / "wall-001"
WALL_SHA256 = "0921a417a2e7bc510953705aebf4c2e86f0aae94f74080268412a6609ae90c14"
NEAR = ROOT / "experiments/E129-eight-four-raised-side-clearance/candidates/three-update-arc.fm2"
FOOT, END = 16163, 16185
NEUTRAL, LEFT, RIGHT, DOWN, RUN_DOWN = "........", ".L......", "R.......", "..D.....", "R.D...B."
STEERING = {
    "near": (NEUTRAL, NEUTRAL, RIGHT, RIGHT),
    "left-first": (LEFT, NEUTRAL, RIGHT, RIGHT),
    "left-second": (NEUTRAL, LEFT, RIGHT, RIGHT),
    "wait-third": (NEUTRAL, NEUTRAL, NEUTRAL, RIGHT),
}


def read_run(folder, sha):
    path = folder / "run.json"
    assert digest(path) == sha
    return json.loads(path.read_text())


def read_candidate(folder, run, episode):
    movie = folder / "candidates" / f"{episode}.fm2"
    assert digest(movie) == run["candidate_sha256"][movie.name]
    return movie


def controller(movie):
    return [row.split("|")[2] for row in movie.read_text().splitlines() if row.startswith("|")]


def footing_seeds():
    selected = {}
    with (WALL / "milestones.csv").open(newline="") as stream:
        for row in csv.DictReader(stream):
            episode = row["episode_id"]
            if episode == "baseline" or row["milestone_id"] != "raised-footing":
                continue
            assert int(row["frame"]) == FOOT
            ram = bytes.fromhex(row["ram_hex"])
            key = tuple(ram[index] for index in (0x6D, 0x86, 0x400, 0x57, 0x700, 0x33, 0x45, 0x490, 0x705, 0x0D))
            selected.setdefault(key, episode)
    assert len(selected) == 125
    return selected.values()


def config(index):
    wall = read_run(WALL, WALL_SHA256)
    near = controller(NEAR)
    assert near[16174:16182] == ["RL......"] * 5 + ["R.....B."] * 3
    trials = []
    choices = [(name, hold, "d", DOWN) for name, hold in product(STEERING, (1, 2, 3))]
    choices.extend((("near", 5, "d", DOWN), ("near", 6, "d", DOWN), ("near", 6, "rbd", RUN_DOWN)))
    for episode in footing_seeds():
        if not episode.startswith(f"s{index}-"):
            continue
        prefix = controller(read_candidate(WALL, wall, episode))[BRANCH:FOOT]
        for steering, hold, pulse, mask in choices:
            tail = list(STEERING[steering]) + [RIGHT] * 7 + near[16174:16182] + [mask, DOWN, DOWN]
            for i in range(hold):
                tail[i] = tail[i][:-1] + "A"
            trials.append(dict(id=f"{episode}-{steering}-a{hold}-{pulse}", edits=edits(prefix + tail, BRANCH)))
    assert len(trials) == (960, 915)[index]
    room = {"0x075f": 7, "0x075c": 3, "0x0770": 1, "0x0772": 3,
            "0x074e": 3, "0x0750": 101, "0x0751": 12, "0x006d": 9, "0x00b5": 1}
    play = {**room, "0x000e": 8}
    events = [event("clear-side", 16168, 16171, {**play, "0x00ce": {"min": 50, "max": 71}, "0x0490": 255}),
              event("pipe-top", 16172, 16183, {**play, "0x00ce": 64, "0x001d": 0}),
              event("effective-down", 16183, 16183, {**play, "0x000b": 4, "0x00ce": 64, "0x001d": 0}),
              event("pipe-entry", 16181, END, {**room, "0x000e": 3, "0x00ce": 64})]
    windows = ((16163, 16170), (16172, END))
    return dict(schema_version=2, branch_frame=BRANCH, end_frame=END, trials=trials,
                milestones=events, references={}, continuations=[],
                trace_windows=[dict(start_frame=a, end_frame=b) for a, b in windows],
                limits=dict(max_episodes=len(trials) + 1,
                            max_emulated_frames=BRANCH + (len(trials) + 2) * (END - BRANCH)))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("seed", type=int, choices=range(len(SEEDS)))
    index = parser.parse_args().seed
    movie = read_candidate(SOURCE, read_run(SOURCE, SOURCE_SHA256), SEEDS[index])
    path = OUT / f"drop-{index}.json"
    with path.open("x") as stream:
        json.dump(config(index), stream, indent=2)
        stream.write("\n")
    subprocess.run([sys.executable, "scripts/try_inputs_v2.py", "--movie", str(movie),
                    "--config", str(path), "--out", str(OUT / f"drop-{index}-001"), "--timeout", "240"],
                   cwd=ROOT, check=True)


if __name__ == "__main__":
    main()
