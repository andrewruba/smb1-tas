#!/usr/bin/env python3
"""Test stock 4-2 camera holds from measured later brick stops."""

import argparse
from collections import defaultdict
import csv
from itertools import product
import json
import subprocess
import sys

from underpass import B, BRANCH, LB, MOVIE, MOVIE_SHA256, OUT, RB, ROOT, digest, edits, event


CONTACT, END = 6941, 6982
FACES = {"left": 2, "right": 1}
SOURCE = OUT / "underpass-001"
LRB = "RL....B."
TURN_PULSES = ((), *((frame,) for frame in range(6944, 6950)), (6944, 6947), (6945, 6948))
FLOOR_PULSES = ((0, 0), (6961, 3), (6961, 4), (6961, 5), (6962, 4))


def seeds(face):
    manifest = SOURCE / "run.json"
    assert digest(manifest) == "11333f5673c363015c918f7f0916d1a2af8ad8490f966ce086c21eda613c1112"
    run = json.loads(manifest.read_text())
    observations = SOURCE / "milestones.csv"
    assert digest(observations) == run["outputs_sha256"][observations.name]
    groups = defaultdict(dict)
    with observations.open() as stream:
        for row in csv.DictReader(stream):
            if row["episode_id"] == "baseline" or row["milestone_id"] != "first-stop":
                continue
            if (int(row["frame"]), int(row["y"]), int(row["y_speed"]), int(row["facing"])) != (CONTACT, 118, 0, face):
                continue
            camera = 256 * int(row["camera_page"]) + int(row["camera_x"])
            if camera in (744, 745, 746):
                x = int(row["x"]) * 256 + int(row["x_sub"])
                groups[camera].setdefault((x, int(row["force"])), row["episode_id"])
    for camera, group in sorted(groups.items()):
        for index, key in enumerate(sorted(group, reverse=True)[:2]):
            filename = group[key] + ".fm2"
            movie = SOURCE / "candidates" / filename
            assert digest(movie) == run["candidate_sha256"][filename]
            pads = [row.split("|")[2] for row in movie.read_text().splitlines() if row.startswith("|")]
            yield f"c{camera}-{index}", pads[BRANCH:CONTACT]


def config(face):
    trials = []
    for (name, prefix), turn, restart, (board, length) in product(
            seeds(face), TURN_PULSES, range(6948, 6952), FLOOR_PULSES):
        if any(frame >= restart for frame in turn):
            continue
        pads = list(prefix)
        for frame in range(CONTACT + 1, END + 1):
            if frame == CONTACT + 1:
                buttons = LB
            elif board <= frame < board + length:
                buttons = LRB
            elif frame >= restart or frame in turn:
                buttons = RB
            else:
                buttons = B
            pads.append(buttons)
        turn_name = "-".join(map(str, turn)) or "0"
        trials.append(dict(id=f"{name}-p{turn_name}-r{restart}-g{board}n{length}", edits=edits(pads)))
    assert 0 < len(trials) <= 960
    events = [event("ground", 6954, 6970, {"0x001d": 0, "0x00ce": 176}),
              event("live-end", END, END, {})]
    windows = ((CONTACT, 6951), (6958, 6966), (END, END))
    return dict(schema_version=2, branch_frame=BRANCH, end_frame=END, trials=trials,
                milestones=events, references={}, continuations=[],
                trace_windows=[dict(start_frame=first, end_frame=last) for first, last in windows],
                limits=dict(max_episodes=len(trials) + 1,
                            max_emulated_frames=BRANCH + (len(trials) + 2) * (END - BRANCH)))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("face", choices=FACES)
    args = parser.parse_args()
    assert digest(MOVIE) == MOVIE_SHA256
    path = OUT / f"recovery-{args.face}.json"
    with path.open("x") as stream:
        json.dump(config(FACES[args.face]), stream, indent=2)
        stream.write("\n")
    subprocess.run([sys.executable, "scripts/try_inputs_v2.py", "--movie", str(MOVIE),
                    "--config", str(path), "--out", str(OUT / f"recovery-{args.face}-001"), "--timeout", "240"],
                   cwd=ROOT, check=True)


if __name__ == "__main__":
    main()
