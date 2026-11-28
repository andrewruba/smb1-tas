#!/usr/bin/env python3
"""Compare stock NES inputs at the ledge between the 4-2 pipes."""

import argparse
import csv
from hashlib import file_digest, sha256
from itertools import groupby, product
import json
from pathlib import Path
import subprocess
import sys


ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "local/experiments/E192"
E136 = ROOT / "experiments/E136-four-two-fast-pipe-crossing"
sys.path.insert(0, str(ROOT / "scripts"))
from try_inputs_v2 import h, validate_config  # noqa: E402

sys.path.insert(0, str(E136))
from near import MOVIE, config as near_config  # noqa: E402

sys.path.remove(str(E136))
BRANCH, SCOUT_END, END = 7069, 7100, 7152
B, RB, LB, LR = "......B.", "R.....B.", ".L....B.", "RL....B."
ROOM = {"0x075f": 3, "0x075c": 1, "0x0770": 1, "0x0772": 3, "0x074e": 2,
        "0x000e": 8, "0x00b5": 1, "0x0750": 47, "0x0751": 0}
SEEDS = {"left": ("j7042-a14-pre1", "676de257e9e69116e86347dc23102cc46e5d03dc97c618c8c87d50674c131132"),
         "right": ("j7040-a16-pre0", "d5138554c4a3d2d1d1f71d7adcda116a6e63b2625afbd13611b6aae743c089f0")}


def digest(path):
    with path.open("rb") as stream:
        return file_digest(stream, "sha256").hexdigest()


def rows(path):
    with path.open(newline="") as stream:
        yield from csv.DictReader(stream)


def source(seed):
    name, expected = SEEDS[seed]
    _, lines, indices, _ = h.read_movie(MOVIE)
    trial = next(trial for trial in near_config()["trials"] if trial["id"] == name)
    content = h.edited_movie(lines, indices, trial)
    assert sha256(content).hexdigest() == expected
    return content


def event(name, first, last, fields):
    return dict(id=name, start_frame=first, end_frame=last, kind="diagnostic", when={**ROOM, **fields})


def job(branch, end, trials, events, trace_start):
    return dict(schema_version=2, branch_frame=branch, end_frame=end, trials=trials, milestones=events,
                references={}, continuations=[], trace_windows=[dict(start_frame=trace_start, end_frame=end)],
                limits=dict(max_episodes=len(trials) + 1,
                            max_emulated_frames=branch + (len(trials) + 2) * (end - branch)))


def edits(pads, branch):
    frame = branch + 1
    result = []
    for buttons, group in groupby(pads):
        length = sum(1 for _ in group)
        result.append(dict(frame=frame, length=length, buttons=buttons))
        frame += length
    return result


def scout():
    trials = []
    for hold, start, length, coast in product(range(1, 6), range(7070, 7077), range(6, 15), (0, 2)):
        pads = dict.fromkeys(range(BRANCH + 1, SCOUT_END + 1), RB)
        pads.update(dict.fromkeys(range(start, start + length), LB))
        pads.update(dict.fromkeys(range(start + length, start + length + coast), B))
        for frame in range(BRANCH + 1, BRANCH + hold + 1):
            pads[frame] = pads[frame][:-1] + "A"
        label = f"a{hold}-b{start}x{length}-c{coast}"
        trials.append(dict(id=label, edits=edits(pads.values(), BRANCH)))
    low = {"0x006d": 4, "0x0086": {"min": 180, "max": 200}, "0x00ce": {"min": 117, "max": 127},
           "0x009f": {"min": 0, "max": 127}, "0x0057": 0, "0x0785": 16}
    support = {"0x006d": 4, "0x0086": {"min": 180, "max": 223}, "0x00ce": 112, "0x001d": 0}
    events = [event("low-ledge", 7078, SCOUT_END, low), event("ledge-support", 7078, SCOUT_END, support),
              event("live-end", SCOUT_END, SCOUT_END, {})]
    return job(BRANCH, SCOUT_END, trials, events, 7077)


def recovery(branch):
    trials = []
    jumps = ((0, 0), *product((7098, 7101, 7104, 7107, 7110), (12, 24)))
    for turn, length, restart, (jump, hold) in product((LB, LR), (1, 2), (5, 7, 9), jumps):
        if jump and jump <= branch:
            continue
        pads = dict.fromkeys(range(branch + 1, branch + restart + 1), B)
        pads.update(dict.fromkeys(range(branch + restart + 1, END + 1), RB))
        pads.update(dict.fromkeys(range(branch + 1, branch + length + 1), turn))
        for frame in range(jump, jump + hold):
            pads[frame] = "R.....BA"
        label = f"t{int(turn == LR)}x{length}-r{restart}-j{jump}a{hold}"
        trials.append(dict(id=label, edits=edits(pads.values(), branch)))
    east = {"0x006d": 4, "0x0086": {"min": 190, "max": 218}, "0x00ce": {"min": 128, "max": 135},
            "0x0057": 0, "0x0490": 253, "0x0785": 16}
    top = {"0x006d": 4, "0x0086": {"min": 212, "max": 254}, "0x00ce": 64, "0x001d": 0}
    events = [event("east-ledge", branch + 1, END, east), event("tall-top", branch + 1, END, top),
              event("live-end", END, END, {})]
    return job(branch, END, trials, events, branch)


def point(row):
    ram = bytes.fromhex(row["ram_hex"])
    return 256 * ram[0x6D] + ram[0x86] + ram[0x400] / 256, 256 * ram[0x71A] + ram[0x71C], int(row["frame"]), ram


def contacts(prefix="scout", required=None):
    grouped = {}
    for seed in SEEDS:
        folder = OUT / f"{prefix}-{seed}-001"
        manifest = json.loads((folder / "run.json").read_text())
        path = folder / "milestones.csv"
        assert manifest["status"] == "complete" and digest(path) == manifest["outputs_sha256"][path.name]
        observed = list(rows(path))
        eligible = {row["episode_id"] for row in observed if row["milestone_id"] == required}
        for row in observed:
            if row["episode_id"] == "baseline" or row["milestone_id"] != "low-ledge":
                continue
            if required and row["episode_id"] not in eligible:
                continue
            x, camera, frame, ram = point(row)
            key = (seed, frame, camera, ram[0xCE], ram[0x9F], ram[0x416], ram[0x433])
            if key not in grouped or grouped[key][0] < x:
                grouped[key] = x, row, folder, manifest
    ordered = sorted(grouped, key=lambda key: (-(grouped[key][0] - key[2]), key[1], -grouped[key][0]))
    selected = {}
    for seed in SEEDS:
        first = next((key for key in ordered if key[0] == seed), None)
        if first:
            selected[first] = grouped[first]
    for key in ordered:
        if len(selected) == 4:
            break
        selected.setdefault(key, grouped[key])
    for key, (_, row, folder, manifest) in selected.items():
        filename = row["episode_id"] + ".fm2"
        movie = folder / "candidates" / filename
        assert digest(movie) == manifest["candidate_sha256"][filename]
        yield key[0], row, movie


def execute(label, movie, config):
    path = OUT / f"{label}.json"
    with path.open("x") as stream:
        json.dump(config, stream, indent=2)
        stream.write("\n")
    subprocess.run([sys.executable, "scripts/try_inputs_v2.py", "--movie", str(movie), "--config", str(path),
                    "--out", str(OUT / f"{label}-001"), "--timeout", "180"], cwd=ROOT, check=True)


def recover(prefix="scout", required=None):
    label = "recovery" if prefix == "scout" else f"{prefix}-recovery"
    for index, (seed, row, movie) in enumerate(contacts(prefix, required), start=1):
        x, camera, frame, ram = point(row)
        print(f"Recovering {seed}/{movie.stem}: {frame}, X={x}, Y={ram[0xce]}, camera {camera}", flush=True)
        execute(f"{label}-{index:02d}-{seed}-{frame}", movie, recovery(frame))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("check", "scout", "recover"))
    parser.add_argument("--seed", choices=SEEDS)
    args = parser.parse_args()
    if args.stage == "check":
        _, _, _, inputs = h.read_movie(MOVIE)
        for seed in SEEDS:
            assert source(seed)
        for cfg in (scout(), recovery(7078), recovery(SCOUT_END)):
            print(validate_config(cfg, inputs)["bounds"])
        return

    OUT.mkdir(parents=True, exist_ok=True)
    if args.stage == "scout":
        if args.seed is None:
            parser.error("scout requires --seed")
        movie = OUT / f"{args.seed}-parent.fm2"
        with movie.open("xb") as stream:
            stream.write(source(args.seed))
        execute(f"scout-{args.seed}", movie, scout())
        return

    recover()


if __name__ == "__main__":
    main()
