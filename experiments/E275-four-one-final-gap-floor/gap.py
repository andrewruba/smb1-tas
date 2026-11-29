#!/usr/bin/env python3
"""Compare stock controller descents at the final 4-1 gap."""

import argparse
from collections import Counter
import csv
from hashlib import file_digest
from itertools import groupby, product
import json
from pathlib import Path
import subprocess
import sys


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
LOCAL = ROOT / "local/experiments"
OUT = LOCAL / "E275"
MAP = LOCAL / "E025/fresh-r000-001"
PINNED = LOCAL / "E060/r000-001"
MOVIE = ROOT / "movies/reference/happylee-smb-warps-1715M.fm2"
ARM = {"drop": (5184, 5245), "retreat": (5209, 5265), "return": (5209, 5294)}
N, RB, LB, LR, LRB = "........", "R.....B.", ".L....B.", "RL......", "RL....B."
PREPS = {"left": LB, "both-run": LRB, "both": LR, "coast": N}
ACTIVE = {"0x075f": 3, "0x075c": 0, "0x0770": 1, "0x0772": 3, "0x000e": 8,
          "0x074e": 1, "0x0750": 194, "0x0751": 6, "0x00b5": 1}
sys.path.insert(0, str(ROOT / "experiments/E164-one-one-early-stair-descent"))
import scout  # noqa: E402


def digest(path):
    with path.open("rb") as stream:
        return file_digest(stream, "sha256").hexdigest()


def rows(path):
    with path.open(newline="") as stream:
        yield from csv.DictReader(stream)


def read_json(path):
    return json.loads(path.read_text())


def signed(byte):
    return (byte + 128) % 256 - 128


def pose(frame, ram):
    x = 256 * ram[0x6D] + ram[0x86] + ram[0x400] / 256
    return dict(frame=frame, x=x, y=ram[0xCE], high=ram[0xB5], state=ram[0x1D],
                vx=signed(ram[0x57]), cache=ram[0x700], force=ram[0x705], vy=signed(ram[0x9F]),
                y_force=ram[0x433], y_fraction=ram[0x416], engine=ram[0x0E],
                facing=ram[0x33], moving=ram[0x45], side=ram[0x490], camera=ram[0x71A] * 256 + ram[0x71C])


def references():
    runtime = read_json(ROOT / "toolchain.json")
    primary = runtime["baseline"]
    report = read_json(MAP / "validation.json")
    assert report["status"] == "complete" and report["input_interventions"] == 0
    assert report["hashes"]["movie"] == digest(MOVIE) == primary["movie_sha256"]
    assert report["hashes"]["emulator"] == runtime["fceux"]["binary_sha256"]
    assert report["hashes"]["rom"] == primary["rom_file_sha256"]
    columns = MAP / "columns.csv"
    assert digest(columns) == report["output_sha256"][columns.name]
    geometry = {int(row["world_column"]) * 16: bytes.fromhex(row["tiles_hex"])
                for row in rows(columns) if row["visit"] == "7"}
    assert geometry[3024][8:] == bytes.fromhex("6161615454")
    assert geometry[3040] == geometry[3056] == bytes(13)
    assert all(geometry[x] == bytes(11) + bytes.fromhex("5454") for x in range(3072, 3328, 16))

    archived = read_json(PINNED / "run.json")
    trace = PINNED / "trace.csv"
    assert archived["status"] == "complete" and archived["movie_sha256"] == primary["movie_sha256"]
    assert digest(trace) == archived["outputs_sha256"][trace.name]
    full = {int(row["frame"]): bytes.fromhex(row["ram_hex"]) for row in rows(trace)
            if min(b for b, _ in ARM.values()) <= int(row["frame"]) <= max(e for _, e in ARM.values())}
    a, b = (pose(frame, full[frame]) for frame in (5184, 5209))
    assert (a["x"], a["y"], a["vx"], a["vy"], a["state"]) == (3005.5625, 93, 40, 0, 1)
    assert (b["x"], b["y"], b["vx"], b["vy"], b["state"]) == (3068.0625, 176, 40, 0, 0)
    pins = dict(movie_sha256=digest(MOVIE), columns_sha256=digest(columns), original_trace_sha256=digest(trace),
                roots=[a, b])
    return full, pins


def config(name, guides=None):
    branch, end = ARM[name]
    exact = scout.movie_rows(MOVIE)
    trials = [scout.trial("stock-repeat", {}, exact)]
    if name == "drop":
        for start, hold, coast in product(range(5185, 5205), range(1, 17), (0, 3, 6)):
            stop, resume = start + hold, start + hold + coast
            masks = {f: LB if start <= f < stop else N if stop <= f < resume else RB
                     for f in range(branch + 1, end + 1)}
            trials.append(scout.trial(f"b{start}-h{hold}-n{coast}", masks, exact))
    if name == "retreat":
        for label, first in PREPS.items():
            masks = {f: first if f == 5210 else LB for f in range(branch + 1, end + 1)}
            trials.append(scout.trial(label, masks, exact))
    if name == "return":
        for label, guide in guides.items():
            left = guide["frame"]
            for before, coast in product(range(-12, 12), (0, 2, 4)):
                switch = left + before
                assert 5211 < switch - coast <= end
                masks = {f: PREPS[label] if f == 5210 else LB if f < switch - coast else
                         N if f < switch else RB for f in range(branch + 1, end + 1)}
                trials.append(scout.trial(f"{label}-r{switch}-n{coast}", masks, exact))

    ground = {**ACTIVE, "0x001d": 0, "0x00ce": 192, "0x006d": 11}
    milestones = [scout.event("lower-edge", branch + 1, end, {**ground, "0x0086": {"min": 230, "max": 253}}),
                  scout.event("lower-inside", branch + 1, end, {**ACTIVE, "0x001d": 0, "0x00ce": 192,
                                                               "0x006d": 12})]
    definition = scout.config(branch, end, trials, milestones)
    definition["trace_windows"] = [dict(start_frame=branch, end_frame=end)]
    return definition


def native(name, guides):
    OUT.mkdir(parents=True, exist_ok=True)
    path = OUT / f"{name}.json"
    path.write_text(json.dumps(config(name, guides), indent=2) + "\n")
    subprocess.run([sys.executable, "-B", str(ROOT / "scripts/try_inputs_v2.py"), "--movie", str(MOVIE),
                    "--config", str(path), "--out", str(OUT / name), "--timeout", "180"],
                   cwd=ROOT, check=True, stdout=sys.stderr)


def observed(name, baseline):
    folder = OUT / name
    trace = folder / "trace.csv"
    report = read_json(folder / "run.json")
    assert report["status"] == "complete" and report["counters"]["control_replays"] == 1
    assert report["outputs_sha256"][trace.name] == digest(trace)
    branch, end = ARM[name]
    for episode, records in groupby(rows(trace), key=lambda row: row["episode_id"]):
        samples = {int(row["frame"]): bytes.fromhex(row["ram_hex"]) for row in records}
        assert list(samples) == list(range(branch, end + 1))
        assert samples[branch] == baseline[branch], episode
        if episode in ("baseline", "stock-repeat"):
            assert all(baseline[f] == b for f, b in samples.items()), episode
        else:
            yield episode, samples


def departures(baseline):
    guides = {}
    for name, samples in observed("retreat", baseline):
        for frame, ram in samples.items():
            out = pose(frame, ram)
            if (3038 <= out["x"] < 3060 and out["y"] >= 176 and out["high"] == 1
                    and out["state"] == 2 and out["engine"] == 8 and out["vx"] < 0):
                guides[name] = out
                break
    return guides


def summarize(name, baseline):
    counts = Counter()
    best = None
    near = None
    for episode, samples in observed(name, baseline):
        counts["changed"] += 1
        grounded = []
        possible_bounce = False
        for frame, ram in samples.items():
            row = pose(frame, ram)
            possible_bounce |= row["vy"] < 0 and frame > ARM[name][0]
            if row["engine"] != 8 or row["high"] != 1 or not 3055 <= row["x"] < 3150:
                continue
            if 192 <= row["y"] <= 196 and (near is None or (row["x"], -row["frame"]) > (near["x"], -near["frame"])):
                near = dict(id=episode, **row)
            if row["state"] == 0 and row["y"] == 192:
                grounded.append(row)
        if grounded:
            counts["lower_footings"] += 1
            if not possible_bounce:
                counts["actor_free_lower_footings"] += 1
            lead = max(grounded, key=lambda row: (row["x"], -row["frame"], row["cache"]))
            if lead["x"] >= 3070:
                counts["interior"] += 1
            if best is None or (lead["x"], -lead["frame"], lead["cache"]) > (best["x"], -best["frame"], best["cache"]):
                best = dict(id=episode, **lead, first_lower=grounded[0], lower_frames=len(grounded),
                            observed_descent=not possible_bounce)
    return dict(observations=dict(counts), best=best, closest_low_band=near, trace_sha256=digest(OUT / name / "trace.csv"))


def verification(name, trial, run_it):
    branch, end = ARM[name]
    native_folder = OUT / name
    movie = native_folder / "candidates" / f"{trial}.fm2"
    folder = OUT / f"pinned-{name}"
    if run_it:
        driver = ROOT / "experiments/E105-eight-four-nearer-fish/verify.py"
        subprocess.run([sys.executable, "-B", str(driver), "--movie", str(movie), "--out", str(folder),
                        "--start", str(branch), "--end", str(end)], cwd=ROOT, check=True, stdout=sys.stderr)
    report = read_json(folder / "validation.json")
    runtime = read_json(ROOT / "toolchain.json")
    trace = folder / "trace.csv"
    assert report["status"] == "complete" and report["trace_sha256"] == digest(trace)
    assert report["hashes"]["movie"] == digest(movie)
    assert report["hashes"]["emulator"] == runtime["fceux"]["binary_sha256"]
    assert report["hashes"]["rom"] == runtime["baseline"]["rom_file_sha256"]
    control, _ = references()
    native_samples = next(s for e, s in observed(name, control) if e == trial)
    pinned_samples = {int(row["frame"]): bytes.fromhex(row["ram_hex"]) for row in rows(trace)}
    assert native_samples == pinned_samples
    return dict(movie_sha256=digest(movie), trace_sha256=digest(trace), matched_frames=len(pinned_samples), trial=trial)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("check", "native", "summary", "verify", "report"))
    parser.add_argument("name", choices=ARM, nargs="?")
    args = parser.parse_args()
    baseline, anchors = references()
    if args.action == "check":
        print(json.dumps(anchors, indent=2))
    elif args.action == "report":
        guides = departures(baseline)
        results = {name: summarize(name, baseline) for name in ("drop", "return")}
        matched = {name: verification(name, (info["best"] or info["closest_low_band"])["id"], False)
                   for name, info in results.items() if (OUT / f"pinned-{name}/validation.json").exists()}
        print(json.dumps(dict(anchors=anchors, departures=guides, results=results, verification=matched), indent=2))
    elif args.name is None:
        parser.error("Select the comparison arm.")
    elif args.action == "native":
        guides = departures(baseline) if args.name == "return" else None
        native(args.name, guides)
    elif args.action == "summary":
        print(json.dumps(departures(baseline) if args.name == "retreat" else summarize(args.name, baseline), indent=2))
    else:
        info = summarize(args.name, baseline)
        witness = info["best"] or info["closest_low_band"]
        print(json.dumps(verification(args.name, witness["id"], True), indent=2))


if __name__ == "__main__":
    main()
