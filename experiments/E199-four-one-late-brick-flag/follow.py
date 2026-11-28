#!/usr/bin/env python3
"""Play fixed controller choices from observed stock NES 4-1 landings."""

import argparse
import csv
from hashlib import sha256
from itertools import product
import json
import subprocess
import sys

from scout import AREA, END, L, OUT, RB, ROOT, event, trial


SOURCE = OUT / "scout-001"
HORIZONTAL = ("........", ".L......", "R.......", "RL......")
LAST_EDIT = 5426


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def archived_starts():
    report = json.loads((SOURCE / "run.json").read_text())
    assert report["status"] == "complete" and report["counters"]["control_replays"] == 1
    trace = SOURCE / "milestones.csv"
    assert digest(trace) == report["outputs_sha256"][trace.name]
    ledges, stop = {}, None
    with trace.open(newline="") as stream:
        for row in csv.DictReader(stream):
            frame = int(row["frame"])
            label = row["milestone_id"]
            if label not in {"brick", "running-flag-floor"}:
                continue
            ram = bytes.fromhex(row["ram_hex"])
            x = (ram[0x6d] * 256 + ram[0x86]) * 16 + (ram[0x400] >> 4)
            movie = SOURCE / "candidates" / f"{row['episode_id']}.fm2"
            checksum = report["candidate_sha256"][movie.name]
            if label == "brick" and ram[0x57] == ram[0x700] == 40:
                pair = (x, movie, checksum)
                if frame not in ledges or (-x, movie) < (-ledges[frame][0], ledges[frame][1]):
                    ledges[frame] = pair
            elif label == "running-flag-floor" and ram[0x57] == 0:
                assert stop is None
                assert (frame, x, ram[0x700]) == (5417, 3586 * 16 + 15, 40)
                stop = (frame, movie, checksum)
    frames = sorted(ledges)
    selected = [(frame, *ledges[frame][1:]) for frame in sorted(set(frames[:4] + frames[-4:]))]
    assert 1 <= len(selected) <= 8 and stop is not None
    for _, movie, checksum in [*selected, stop]:
        assert digest(movie) == checksum
    return selected, stop


def job(branch, trials, *, observe_launch=False):
    distinct = {}
    for entry in trials:
        distinct.setdefault(json.dumps(entry["edits"]), entry)
    active = {**AREA, "0x000e": 8}
    near_floor = {**active, "0x001d": 0, "0x00ce": 176, "0x006d": 14,
                  "0x0086": {"min": 0, "max": 10}}
    flag = {**AREA, "0x000e": {"min": 4, "max": 5}, "0x001d": 3}
    start = max(5410, branch + 1)
    milestones = [event("flag", branch + 1, END, flag),
                  event("direct-flag", branch + 1, END, {**flag, "0x000e": 5}),
                  event("low-direct-flag", branch + 1, END,
                        {**flag, "0x000e": 5, "0x070f": {"min": 165, "max": 167}})]
    if not observe_launch:
        milestones[:0] = [event("flag-floor", start, 5432, near_floor),
                          event("running-flag-floor", start, 5432,
                                {**near_floor, "0x0700": {"min": 25, "max": 40}})]
    return dict(schema_version=2, branch_frame=branch, end_frame=END, trials=list(distinct.values()),
                milestones=milestones, references={}, continuations=[],
                trace_windows=[dict(start_frame=5418, end_frame=5424)] if observe_launch else [],
                limits=dict(max_episodes=len(distinct) + 1,
                            max_emulated_frames=branch + (len(distinct) + 2) * (END - branch)))


def support(branch, original):
    jumps = [(0, 0), *product(range(1, 9), (1, 2, 4, 7))]
    trials = []
    for (offset, hold), (preparation, first) in product(jumps, enumerate((RB, L, "......B."))):
        pads = dict.fromkeys(range(branch + 1, LAST_EDIT + 1), RB)
        pads[branch + 1] = first
        for frame in range(branch + offset, branch + offset + hold):
            pads[frame] = RB[:-1] + "A"
        trials.append(trial(f"brick-j{offset}h{hold}-{preparation}", pads, original))
    return job(branch, trials)


def cache(branch, original):
    trials = []
    for index, (first, second, hold) in enumerate(product(HORIZONTAL, HORIZONTAL, (1, 2, 3)), 1):
        edges = (first, second, RB)
        pads = dict.fromkeys(range(branch + 1, LAST_EDIT + 1), RB)
        for elapsed, pad in enumerate(edges, 1):
            pads[branch + elapsed] = pad[:-1] + "A" if elapsed <= hold else pad
        trials.append(trial(f"cached-jump-{index:02d}", pads, original))
    return job(branch, trials, observe_launch=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    parser.add_argument("--cache-only", action="store_true")
    args = parser.parse_args()
    sys.path.insert(0, str(ROOT / "scripts"))
    from try_inputs_v2 import h, validate_config

    selected, stop = archived_starts()
    if args.cache_only:
        sources = [("cache-replay", cache, stop)]
    else:
        sources = [(f"brick-{index:02d}", support, point) for index, point in enumerate(selected, 1)]
        sources.append(("cache", cache, stop))
    for batch, make, (branch, movie, _) in sources:
        original = [line.split("|")[2] for line in movie.read_text().splitlines() if line.startswith("|")]
        definition = make(branch, original)
        validate_config(definition, h.read_movie(movie)[3])
        print(batch, movie.name, definition["limits"], flush=True)
        if not args.check:
            path = OUT / f"{batch}.json"
            with path.open("x") as stream:
                stream.write(json.dumps(definition, indent=2) + "\n")
            subprocess.run([sys.executable, str(ROOT / "scripts/try_inputs_v2.py"), "--movie", str(movie),
                            "--config", str(path), "--out", str(OUT / f"{batch}-001"), "--timeout", "180"],
                           cwd=ROOT, check=True)


if __name__ == "__main__":
    main()
