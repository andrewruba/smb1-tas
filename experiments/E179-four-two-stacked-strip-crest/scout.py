#!/usr/bin/env python3
"""Compare stock NES controller approaches to the stacked 4-2 brick rows."""

import argparse
import csv
from hashlib import file_digest
from itertools import groupby, product
import json
from pathlib import Path
import subprocess
import sys


ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "local/experiments/E179"
MOVIE = ROOT / "experiments/E130-four-two-shelf-descent/candidates/early-shelf-ground.fm2"
MOVIE_SHA256 = "65669e2b491a168e0289148222e5e86699d0b5f7e17d3488f5490a672f17c5e6"
BRANCH, FIRST_CONTACT, SCOUT_END, END = 6896, 6909, 6927, 6982
B, LB, RB, LRB = "......B.", ".L....B.", "R.....B.", "RL....B."
TURN = (LB, LB, B, B, RB, B)
ROOM = {"0x075f": 3, "0x075c": 1, "0x0770": 1, "0x0772": 3, "0x074e": 2,
        "0x000e": 8, "0x00b5": 1, "0x0750": 47, "0x0751": 0}


def digest(path):
    with path.open("rb") as stream:
        return file_digest(stream, "sha256").hexdigest()


def rows(path):
    with path.open(newline="") as stream:
        yield from csv.DictReader(stream)


def event(name, start, end, fields):
    return dict(id=name, kind="diagnostic", start_frame=start, end_frame=end, when={**ROOM, **fields})


def job(branch, end, trials, events, windows):
    return dict(schema_version=2, branch_frame=branch, end_frame=end, trials=trials,
                milestones=events, references={}, continuations=[],
                trace_windows=[dict(start_frame=first, end_frame=last) for first, last in windows],
                limits=dict(max_episodes=len(trials) + 1,
                            max_emulated_frames=branch + (len(trials) + 2) * (end - branch)))


def edits(masks, branch):
    frame, spans = branch + 1, []
    for buttons, group in groupby(masks):
        length = sum(1 for _ in group)
        spans.append(dict(frame=frame, length=length, buttons=buttons))
        frame += length
    return spans


def scout():
    histories = {}
    for launch, hold, prep, turn, coast in product(range(6897, 6903), range(8, 15), (False, True),
                                                   (False, True), (0, 6908, 6910, 6912, 6914)):
        if prep and launch == BRANCH + 1:
            continue
        pads = dict.fromkeys(range(BRANCH + 1, SCOUT_END + 1), RB)
        if prep:
            pads[launch - 1] = LB
        if turn:
            pads.update(dict(enumerate(TURN, start=launch)))
        if coast:
            pads[coast] = B
        for frame in range(launch, launch + hold):
            pads[frame] = pads[frame][:-1] + "A"
        name = f"j{launch}-a{hold}-p{int(prep)}-t{int(turn)}-c{coast}"
        histories.setdefault(tuple(pads.values()), name)
    trials = [dict(id=label, edits=edits(masks, BRANCH)) for masks, label in histories.items()]
    upper = {"0x006d": 3, "0x0086": {"min": 20, "max": 35}, "0x00ce": {"min": 53, "max": 63},
             "0x009f": {"min": 0, "max": 127}, "0x0057": 0, "0x0785": 16}
    support = {"0x006d": 3, "0x0086": {"min": 20, "max": 63}, "0x00ce": 48, "0x001d": 0}
    events = [event("upper-contact", FIRST_CONTACT, SCOUT_END, upper),
              event("upper-support", FIRST_CONTACT, SCOUT_END, support),
              event("live-end", SCOUT_END, SCOUT_END, {})]
    return job(BRANCH, SCOUT_END, trials, events, [(FIRST_CONTACT, SCOUT_END)])


def recovery(branch):
    trials = []
    for left, restart, pulse, boost, bridge in product((1, 2), range(7, 11), (False, True),
                                                      (0, 18, 19, 20), (6944, 6946, 6948)):
        pads = dict.fromkeys(range(branch + 1, END + 1), B)
        pads[branch + left] = LB
        if pulse:
            pads[branch + 6] = RB
        pads.update(dict.fromkeys(range(branch + restart, END + 1), RB))
        if boost:
            pads.update(dict.fromkeys(range(branch + boost, branch + boost + 4), LRB))
        pads[bridge] = pads[bridge][:-1] + "A"
        name = f"l{left}-r{restart}-p{int(pulse)}-g{boost}-j{bridge}"
        trials.append(dict(id=name, edits=edits(pads.values(), branch)))
    lower = {"0x006d": 3, "0x0086": {"min": 20, "max": 63}, "0x00ce": 112, "0x001d": 0}
    held = {"0x006d": 3, "0x0086": {"min": 20, "max": 63}, "0x0785": 1}
    events = [event("lower-row", branch + 1, END, lower), event("last-hold", branch + 1, END, held),
              event("live-end", END, END, {})]
    return job(branch, END, trials, events, [(branch, END)])


def world_x(row):
    return int(row["x_page"]) * 256 + int(row["x"]) + int(row["x_sub"]) / 256


def camera_x(row):
    return int(row["camera_page"]) * 256 + int(row["camera_x"])


def contacts():
    folder = OUT / "scout-001"
    manifest = json.loads((folder / "run.json").read_text())
    path = folder / "milestones.csv"
    assert manifest["status"] == "complete" and digest(path) == manifest["outputs_sha256"][path.name]
    fields = ("frame", "y", "y_speed", "y_fraction", "y_dummy", "fall_force")
    groups = {}
    candidates = [row for row in rows(path) if row["episode_id"] != "baseline" and row["milestone_id"] == "upper-contact"]
    for row in sorted(candidates, key=lambda item: (world_x(item) - camera_x(item), -int(item["frame"]), world_x(item)),
                      reverse=True):
        key = (*[int(row[field]) for field in fields], camera_x(row))
        groups.setdefault(key, row)
    selected = {}
    for row in groups.values():
        selected.setdefault((row["frame"], row["y"]), row)
    for row in list(selected.values())[:5]:
        filename = row["episode_id"] + ".fm2"
        path = folder / "candidates" / filename
        assert digest(path) == manifest["candidate_sha256"][filename]
        yield row, path


def execute(name, movie, config):
    path = OUT / f"{name}.json"
    with path.open("x") as stream:
        json.dump(config, stream, indent=2)
        stream.write("\n")
    subprocess.run([sys.executable, "scripts/try_inputs_v2.py", "--movie", str(movie), "--config", str(path),
                    "--out", str(OUT / f"{name}-001"), "--timeout", "180"], cwd=ROOT, check=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("check", "scout", "recover"))
    args = parser.parse_args()
    assert digest(MOVIE) == MOVIE_SHA256
    if args.stage == "check":
        sys.path.insert(0, str(ROOT / "scripts"))
        from try_inputs_v2 import h, validate_config

        _, _, _, inputs = h.read_movie(MOVIE)
        for config in (scout(), recovery(FIRST_CONTACT), recovery(SCOUT_END)):
            print(validate_config(config, inputs)["bounds"])
        return

    OUT.mkdir(parents=True, exist_ok=True)
    if args.stage == "scout":
        execute("scout", MOVIE, scout())
        return

    for index, (row, path) in enumerate(contacts(), start=1):
        frame = int(row["frame"])
        print(f"Recovering {path.stem} from {frame}, X={world_x(row)}, Y={row['y']}, camera={camera_x(row)}", flush=True)
        execute(f"recovery-{index:02d}-{frame}-{path.stem}", path, recovery(frame))


if __name__ == "__main__":
    main()
