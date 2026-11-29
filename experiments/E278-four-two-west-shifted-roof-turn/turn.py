#!/usr/bin/env python3
"""Compare short 4-2 roof coasts with the archived E122 and E132 brakes."""

import argparse
from collections import Counter
import csv
from hashlib import file_digest, sha256
from itertools import groupby, product
import json
from pathlib import Path
import runpy
import subprocess
import sys


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
LOCAL = ROOT / "local/experiments"
OUT = LOCAL / "E278"
NATIVE = OUT / "native-001"
PINNED = OUT / "fceux-selected-001"
PARENT = ROOT / "experiments/E122-four-two-facing-clip-exit/candidates/world-eight-7711.fm2"
ARCHIVE = LOCAL / "E122/fceux-retimed-roof-001"
BRAKES = ROOT / "experiments/E132-four-two-earlier-roof-force/scout.py"
FIRST, SETUP, LAST = 7596, 7620, 7662
MOUTH = 812 * 16 + 15
N, R, L, LR, B, RB = "........", "R.......", ".L......", "RL......", "......B.", "R.....B."


def digest(path):
    with path.open("rb") as stream:
        return file_digest(stream, "sha256").hexdigest()


def read_json(path):
    return json.loads(path.read_text())


def rows(path):
    with path.open(newline="") as stream:
        yield from csv.DictReader(stream)


def read_trace(path):
    return {int(row["frame"]): bytes.fromhex(row["ram_hex"]) for row in rows(path)
            if FIRST <= int(row["frame"]) <= LAST}


def pose(frame, ram):
    return dict(frame=frame, x16=4096 * ram[0x6D] + 16 * ram[0x86] + ram[0x400] // 16,
                y=ram[0xCE], state=ram[0x1D], raw_speed=(ram[0x57] + 128) % 256 - 128,
                speed_cache=ram[0x700], force=ram[0x705], side_mask=ram[0x490],
                timer=ram[0x785], camera=256 * ram[0x71A] + ram[0x71C], lock=ram[0x723],
                warp=ram[0x6D6], engine=ram[0x0E])


def active(p):
    return (p["camera"], p["lock"], p["warp"], p["engine"]) == (770, 1, 6, 8)


def relaxed_return(p):
    return p["x16"] - sum(min(40, -p["raw_speed"] + 2 * t) for t in range(1, 7710 - p["frame"] + 1))


def references():
    report = read_json(ARCHIVE / "validation.json")
    runtime = read_json(ROOT / "toolchain.json")
    trace = ARCHIVE / "trace.csv"
    assert report["status"] == "complete"
    assert digest(PARENT) == report["hashes"]["movie"] == "2410d4d8c12f2730db20185fd8515c009a3a54cf50688eaa1eb595ee221c5668"
    assert digest(trace) == report["trace_sha256"]
    assert report["hashes"]["rom"] == runtime["baseline"]["rom_file_sha256"]
    assert report["hashes"]["emulator"] == runtime["fceux"]["binary_sha256"]
    records = read_trace(trace)
    assert list(records) == list(range(FIRST, LAST + 1))
    assert sha256(records[FIRST]).hexdigest() == "92baefaf19041238674fb104d8dacb84483fbe4be2a1b471813e0e14ac7154f4"
    p = pose(FIRST, records[FIRST])
    assert active(p) and (p["x16"], p["y"], p["state"], p["raw_speed"], p["force"]) == (14113, 32, 0, 40, 72)
    return records, digest(trace)


def config():
    pads = [line.split("|")[2] for line in PARENT.read_text().splitlines() if line.startswith("|")]
    original = tuple(pads[FIRST:LAST])
    split = SETUP - FIRST
    prefixes = {"stock": original[:split]}
    for frame, length in product(range(7597, 7611), (1, 2, 3)):
        before = frame - FIRST - 1
        prefixes[f"b{frame}-{length}"] = (RB,) * before + (B,) * length + (RB,) * (split - before - length)
    tails = {"parent": original[split:]}
    for release, starts in runpy.run_path(str(BRAKES))["BRAKES"].items():
        for index, start in enumerate(starts, 1):
            brake = tuple((N, R, L, LR)[mask] for mask in start)
            tails[f"d{release}-{index}"] = brake + (N,) * (release - SETUP - len(brake)) + (L,) * (LAST - release)

    trials = []
    seen = {original}
    for (lead, prefix), (turn, tail) in product(prefixes.items(), tails.items()):
        signature = prefix + tail
        if signature in seen:
            continue
        seen.add(signature)
        frame = FIRST + 1
        edits = []
        for pad, group in groupby(signature):
            length = sum(1 for _ in group)
            edits.append(dict(frame=frame, length=length, buttons=pad))
            frame += length
        assert frame == LAST + 1
        trials.append(dict(id=f"{lead}-{turn}", edits=edits))
    assert len(trials) <= 558
    support = dict(id="right-pipe-support", kind="diagnostic", start_frame=7654, end_frame=LAST,
                   when={"0x000e": 8, "0x001d": 0, "0x00ce": 128, "0x06d6": 6})
    return dict(schema_version=2, branch_frame=FIRST, end_frame=LAST, trials=trials,
                milestones=[support], references={}, continuations=[],
                trace_windows=[dict(start_frame=FIRST, end_frame=LAST)],
                limits=dict(max_episodes=559, max_emulated_frames=44556))


def inspect(archive, archive_sha):
    trace = NATIVE / "trace.csv"
    receipt = read_json(NATIVE / "run.json")
    assert receipt["status"] == "complete" and receipt["counters"]["comparison_frames"] == LAST - FIRST
    assert receipt["outputs_sha256"][trace.name] == digest(trace)
    assert receipt["hashes_sha256"]["config"] == digest(OUT / "search.json")
    assert receipt["hashes_sha256"]["movie"] == digest(PARENT)
    assert receipt["hashes_sha256"]["rom"] == read_json(ROOT / "toolchain.json")["baseline"]["rom_file_sha256"]
    counts, offsets, openings = Counter(mouth_qualified=0), Counter(), {}
    leaders = []
    traces = {}
    for trial, group in groupby(rows(trace), key=lambda row: row["episode_id"]):
        records = {int(row["frame"]): bytes.fromhex(row["ram_hex"]) for row in group}
        assert list(records) == list(range(FIRST, LAST + 1)) and records[FIRST] == archive[FIRST]
        if trial == "baseline":
            assert records == archive
        else:
            counts["changed"] += 1
        p = pose(SETUP, records[SETUP])
        lead = trial.rsplit("-", 1)[0] if trial.endswith("-parent") else trial.rsplit("-", 2)[0]
        assert p == openings.setdefault(lead, p)
        if trial == "baseline" or lead == "stock" or p["x16"] == 15073:
            continue
        offsets[p["x16"] - 15073] += 1
        if not (active(p) and (p["y"], p["state"], p["raw_speed"]) == (32, 0, 40)):
            continue
        counts["shifted_running"] += 1
        later = [pose(f, records[f]) for f in range(SETUP + 1, LAST + 1)]
        release = next((q for q in later if active(q) and (q["y"], q["state"]) == (32, 2)), None)
        if release is None:
            continue
        counts["shifted_releases"] += 1
        support = next((q for q in later if active(q) and (q["y"], q["state"]) == (128, 0)
                        and 916 * 16 <= q["x16"] < 957 * 16), None)
        if support is None:
            continue
        counts["shifted_supports"] += 1
        projected = relaxed_return(support)
        if projected <= MOUTH:
            counts["mouth_qualified"] += 1
        leaders.append(dict(trial=trial, setup=p, release=release, support=support, projected_x16=projected))
        traces[trial] = records
    leaders.sort(key=lambda q: (q["projected_x16"], q["support"]["frame"], q["trial"]))
    stock = pose(7659, archive[7659])
    assert relaxed_return(stock) == 13020
    report = dict(definition_commit=receipt["source"]["commit"], native_counters=receipt["counters"],
                  counts=dict(counts), offsets_x16=dict(sorted(offsets.items())),
                  changed_preparations=len(openings) - 2, mouth_x16=MOUTH,
                  stock_support=stock, stock_projected_x16=relaxed_return(stock),
                  leaders=leaders[:8], archive_trace_sha256=archive_sha, native_trace_sha256=digest(trace))
    if leaders:
        trial = leaders[0]["trial"]
        movie = NATIVE / "candidates" / f"{trial}.fm2"
        report["selected"] = dict(trial=trial, movie_sha256=digest(movie))
        if (PINNED / "validation.json").exists():
            pinned = read_json(PINNED / "validation.json")
            record = PINNED / "trace.csv"
            runtime = read_json(ROOT / "toolchain.json")
            assert pinned["status"] == "complete" and pinned["hashes"]["movie"] == digest(movie)
            assert pinned["hashes"]["emulator"] == runtime["fceux"]["binary_sha256"]
            assert pinned["hashes"]["rom"] == runtime["baseline"]["rom_file_sha256"]
            assert digest(record) == pinned["trace_sha256"] and read_trace(record) == traces[trial]
            report["selected"]["pinned_trace_sha256"] = digest(record)
            report["selected"]["matched_ram_frames"] = len(traces[trial])
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("config", "run", "report"))
    args = parser.parse_args()
    archive, archive_sha = references()
    if args.action == "config":
        print(json.dumps(config(), indent=2))
        return
    if args.action == "run":
        OUT.mkdir(parents=True, exist_ok=True)
        path = OUT / "search.json"
        with path.open("x") as stream:
            stream.write(json.dumps(config(), indent=2) + "\n")
        subprocess.run([sys.executable, "-B", "scripts/try_inputs_v2.py", "--movie", str(PARENT),
                        "--config", str(path), "--out", str(NATIVE)], cwd=ROOT, check=True)
        return
    print(json.dumps(inspect(archive, archive_sha), indent=2))


if __name__ == "__main__":
    main()
