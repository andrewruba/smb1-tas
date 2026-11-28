#!/usr/bin/env python3
"""Screen controller inputs for the staircase and flag in stock NES SMB1."""

import argparse
import csv
from hashlib import sha256
from itertools import groupby, product
import json
from pathlib import Path
import subprocess
import sys


ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "local/experiments/E164"
PARENTS = {
    "stock": (ROOT / "movies/reference/happylee-smb-warps-1715M.fm2",
              "66f28af696f95f642ae962829d51a4d7071ee3255cf39b277c84c6f3ff6e191b"),
    "lead": (ROOT / "experiments/E090-one-one-surface-lead/candidates/faster-surface-start.fm2",
             "31eb15d1049b77037f865c260caebc43293b5061f0e8f25aa1c4b014ed250efd"),
}
SCOUT_BRANCH, CONTACT_BRANCH, END = 1201, 1278, 1293
TIMING_BRANCH, TIMING_END = 1048, 2520
N, L, R, LR, RB = "........", ".L......", "R.......", "RL......", "R.....B."
HORIZONTAL = (N, L, R, LR)
ACTIVE = {"0x075f": 0, "0x0770": 1, "0x0772": 3}
SURFACE = {**ACTIVE, "0x075c": 0, "0x074e": 1, "0x0750": 194,
           "0x0751": 0, "0x00b5": 1}
FLAG = {**SURFACE, "0x000e": 5, "0x001d": 3}


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def movie_rows(path):
    return [line.split("|")[1:4] for line in path.read_text().splitlines() if line.startswith("|")]


def event(name, first, last, when, kind="diagnostic"):
    return dict(id=name, kind=kind, start_frame=first, end_frame=last, when=when)


def trial(name, pads, rows):
    changes = sorted(frame for frame, pad in pads.items() if pad != rows[frame - 1][1])
    edits = []
    for _, group in groupby(enumerate(changes), key=lambda entry: (entry[1] - entry[0], pads[entry[1]])):
        frames = [frame for _, frame in group]
        edits.append(dict(frame=frames[0], length=len(frames), buttons=pads[frames[0]]))
    return dict(id=name, edits=edits)


def config(branch, end, trials, milestones):
    distinct = {}
    for entry in trials:
        distinct.setdefault(json.dumps(entry["edits"]), entry)
    return dict(schema_version=2, branch_frame=branch, end_frame=end,
                trials=list(distinct.values()), milestones=milestones,
                references={}, continuations=[],
                limits=dict(max_episodes=len(distinct) + 1,
                            max_emulated_frames=branch + (len(distinct) + 2) * (end - branch)))


def scout(rows):
    second = [(0, 0), *product((1221, 1224, 1227, 1230, 1232, 1234), (1, 3))]
    trials = []
    for launch, hold, (jump, duration) in product(range(1202, 1206), range(6, 18), second):
        pads = dict.fromkeys(range(1202, 1240), RB)
        for frame in (*range(launch, launch + hold), *range(jump, jump + duration)):
            pads[frame] = RB[:-1] + "A"
        trials.append(trial(f"j{launch}h{hold}-j{jump}h{duration}", pads, rows))
    top = {**SURFACE, "0x000e": 8, "0x001d": 0, "0x00ce": 48, "0x0057": 40}
    milestones = [event("early-top", 1213, 1229, top),
                  event("approach", CONTACT_BRANCH, CONTACT_BRANCH, {**SURFACE, "0x000e": 8}),
                  *contact_milestones()]
    return config(SCOUT_BRANCH, END, trials, milestones)


def contact_milestones():
    floor = {**SURFACE, "0x000e": 8, "0x001d": 0, "0x00ce": 176, "0x006d": 12,
             "0x0086": {"min": 75, "max": 94}}
    return [event("early-floor", 1279, 1284, floor), event("direct-flag", 1279, END, FLAG)]


def contact(rows):
    trials = []
    choices = product((N, R, L), HORIZONTAL, HORIZONTAL, range(1283, 1287), (2, 3))
    for index, (before, prepare, launch, jump, delay) in enumerate(choices, 1):
        pads = {1280: before, jump - 1: prepare, jump: launch[:-1] + "A"}
        pads.update(dict.fromkeys(range(jump + 1, jump + delay), N))
        pads[jump + delay] = R
        trials.append(trial(f"jump-{index:03d}", pads, rows))
    return config(CONTACT_BRANCH, END, trials, contact_milestones())


def events(batch):
    folder = OUT / f"{batch}-001"
    path = folder / "milestones.csv"
    run = json.loads((folder / "run.json").read_text())
    assert run["status"] == "complete" and run["outputs_sha256"][path.name] == digest(path)
    with path.open(newline="") as stream:
        for row in csv.DictReader(stream):
            ram = bytes.fromhex(row["ram_hex"])
            movie = folder / "candidates" / f"{row['episode_id']}.fm2"
            yield row["milestone_id"], int(row["frame"]), ram, movie, run["candidate_sha256"][movie.name]


def scout_batches():
    return [f"scout-{name}" for name in PARENTS]


def contact_seeds():
    ranked = []
    for batch in scout_batches():
        observed = list(events(batch))
        early = {movie for label, _, _, movie, _ in observed if label == "early-top"}
        for label, _, ram, movie, checksum in observed:
            if label != "approach" or movie not in early or movie.stem == "baseline":
                continue
            x = (ram[0x6d] * 256 + ram[0x86]) * 16 + (ram[0x400] >> 4)
            y, speed = ram[0xce], ram[0x57]
            if x >= 3145.5 * 16 and 145 <= y <= 176 and 24 <= speed <= 40:
                band = 0 if y <= 155 else 1 if y <= 164 else 2
                ranked.append((-x, -speed, batch, movie, checksum, ram, band))
    seen_ram, seen_bands = set(), set()
    selected = []
    for _, _, batch, movie, checksum, ram, band in sorted(ranked):
        if ram in seen_ram or (batch, band) in seen_bands:
            continue
        assert digest(movie) == checksum
        seen_ram.add(ram)
        seen_bands.add((batch, band))
        selected.append(movie)
    assert len(selected) <= 6
    return selected


def timing(rows, selected):
    trials = [trial("stock-repeat", {}, rows)]
    for index, (_, _, movie, checksum) in enumerate(selected, 1):
        assert digest(movie) == checksum
        candidate = movie_rows(movie)
        assert len(candidate) == len(rows)
        assert all((a[0], a[2]) == (b[0], b[2]) for a, b in zip(rows, candidate))
        assert candidate[:TIMING_BRANCH] == rows[:TIMING_BRANCH]
        assert candidate[END:TIMING_END] == rows[END:TIMING_END]
        pads = {frame: candidate[frame - 1][1] for frame in range(TIMING_BRANCH + 1, END + 1)}
        trials.append(trial(f"flag-{index:02d}", pads, rows))
    one_two = {**ACTIVE, "0x000e": 8, "0x075c": 1, "0x074e": 2,
               "0x0750": 192, "0x0751": 0, "0x006d": 0}
    milestones = [event("castle", 1279, 1550, {**ACTIVE, "0x000e": 5, "0x0746": 2}),
                  event("timer-write", 1500, 1900, {**ACTIVE, "0x000e": 5, "0x0746": 4, "0x0796": 6}),
                  event("one-two", 2340, TIMING_END, one_two, kind="section")]
    return config(TIMING_BRANCH, TIMING_END, trials, milestones)


def timing_seeds(batches):
    distinct = {}
    addresses = (0x33, 0x45, 0x400, 0x416, 0x479, 0x700, 0x703, 0x70f,
                 0x71a, 0x71c, 0x77f, 0x7f8, 0x7f9, 0x7fa)
    for batch in batches:
        for label, frame, ram, movie, checksum in events(batch):
            if label != "direct-flag" or movie.stem == "baseline" or frame > 1289:
                continue
            y, moving, fraction = ram[0xce], ram[0x45], ram[0x400]
            if frame <= 1287 or y != 164 or (frame == 1288 and moving == 1 and fraction >= 176):
                key = (frame, y, bytes(ram[address] for address in addresses))
                distinct.setdefault(key, (frame, -fraction, movie, checksum))
    return sorted(distinct.values())[:12]


def run(batch, movie, job):
    OUT.mkdir(parents=True, exist_ok=True)
    path = OUT / f"{batch}.json"
    with path.open("x") as stream:
        json.dump(job, stream, indent=2)
        stream.write("\n")
    subprocess.run([sys.executable, str(ROOT / "scripts/try_inputs_v2.py"), "--movie", str(movie),
                    "--config", str(path), "--out", str(OUT / f"{batch}-001"), "--timeout", "180"],
                   cwd=ROOT, check=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    stages = parser.add_subparsers(dest="stage", required=True)
    scout_parser = stages.add_parser("scout")
    scout_parser.add_argument("parent", choices=PARENTS)
    for stage in ("check", "contact", "timing"):
        stages.add_parser(stage)
    args = parser.parse_args()
    for movie, checksum in PARENTS.values():
        assert digest(movie) == checksum
    stock, _ = PARENTS["stock"]
    if args.stage == "check":
        sys.path.insert(0, str(ROOT / "scripts"))
        from try_inputs_v2 import h, validate_config
        for name, (movie, _) in PARENTS.items():
            job = scout(movie_rows(movie))
            assert len(job["trials"]) == 621
            validate_config(job, h.read_movie(movie)[3])
            print(name, job["limits"])
        stock_rows = movie_rows(stock)
        stock_inputs = h.read_movie(stock)[3]
        validate_config(contact(stock_rows), stock_inputs)
        validate_config(timing(stock_rows, []), stock_inputs)
    elif args.stage == "scout":
        movie, _ = PARENTS[args.parent]
        run(f"scout-{args.parent}", movie, scout(movie_rows(movie)))
    else:
        selected = contact_seeds()
        batches = [f"contact-{index:02d}" for index in range(1, len(selected) + 1)]
        if args.stage == "contact":
            print(f"{len(selected)} qualifying approaches", flush=True)
            for batch, movie in zip(batches, selected):
                print(f"{batch}: {movie}", flush=True)
                run(batch, movie, contact(movie_rows(movie)))
        else:
            finalists = timing_seeds([*scout_batches(), *batches])
            print(f"{len(finalists)} qualifying flag contacts", flush=True)
            if finalists:
                run("timing", stock, timing(movie_rows(stock), finalists))


if __name__ == "__main__":
    main()
