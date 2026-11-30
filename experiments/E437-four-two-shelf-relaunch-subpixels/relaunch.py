#!/usr/bin/env python3
"""Compare small NES controller changes around E311's first shelf landing."""

from itertools import product
import argparse
import importlib.util
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
OUT = ROOT / "local/experiments/E437"
HELPER = HERE.parent / "E434-four-two-west-return-subpixels/trim.py"
spec = importlib.util.spec_from_file_location("shelf_replays", HELPER)
replays = importlib.util.module_from_spec(spec)
spec.loader.exec_module(replays)
replays.OUT = replays.floor.OUT = OUT
replays.CHECK = replays.END = 6857
stairs = replays.stairs
floor = replays.floor
MOVIE = replays.MOVIES["e311"]
FIRST, LAST = 6812, 6857
DATES = (6814, 6824, 6843, LAST)
R, L, B, A = 1, 2, 64, 128
HORIZONTAL_B = R | L | B
MASKS = (0, R, L, R | L, B, R | B, L | B, R | L | B)


def controls():
    rows, trace_hash = stairs.pinned(replays.PINS["e311"], MOVIE, FIRST, LAST)
    evidence = floor.load(floor.E311 / "evidence.json")
    assert trace_hash == evidence["transferred_trace_sha256"]
    assert floor.digest(MOVIE) == evidence["transferred_sha256"]
    root = sample(FIRST, rows[FIRST])
    assert (root["x16"], root["y"], root["camera"], root["raw"], root["force"], root["side_timer"]) == (
        493 * 16, 109, 361, 24, 48, 1,
    )
    return rows, trace_hash


def schedules(pads):
    singles = {}
    for date in range(6813, 6825):
        for bits in MASKS:
            changed = (pads[date] & ~HORIZONTAL_B) | bits
            if changed != pads[date]:
                singles[f"f{date}-p{changed:03}"] = {date: changed}

    combinations = {}
    coast = (B, R | B)
    unique = {tuple(edits.items()) for edits in singles.values()}
    for p13, p14, p15, p16, launch in product(coast, coast, (B, R | B, L | B, R | L | B),
                                                (B, R | B, L | B, R | L | B), (6816, 6817, 6818)):
        pattern = {6813: p13, 6814: p14, 6815: p15, 6816: p16, 6817: R | B, 6818: R | B}
        pattern[launch] = R | B | A
        edits = {date: pad for date, pad in pattern.items() if pad != pads[date]}
        key = tuple(edits.items())
        if edits and key not in unique:
            unique.add(key)
            combinations[f"setup-{len(combinations) + 1:03}"] = edits
    return singles, combinations


def sample(date, ram):
    data = floor.describe(date, ram)
    x16 = stairs.pose(ram).x
    camera = ram[0x71A] * 256 + ram[0x71C]
    return dict(data, x16=x16, camera=camera, separation=x16 // 16 - camera,
                live=(ram[0x75F], ram[0x75C], ram[0x770], ram[0x772], ram[0x0E], ram[0xB5]) == (3, 1, 1, 3, 8, 1))


def summarize(label, cases, grouped, control):
    reports = []
    for case, edits in cases.items():
        rows = grouped[case]
        samples = {date: sample(date, ram) for date, ram in rows.items()}
        gains = {date: row["x16"] - control[date]["x16"] for date, row in samples.items()
                 if row["live"] and row["separation"] >= 132 and row["x16"] > control[date]["x16"]}
        ground = next((date for date, row in samples.items() if row["live"] and row["state"] == 0), None)
        cap = next((date for date, row in samples.items() if row["live"] and row["raw"] == 40), None)
        reports.append(dict(batch=label, case=case, edits=edits, ground=ground, cap=cap,
                            samples={date: samples[date] for date in DATES}, gains=gains))
    return reports


def follow_cases(singles, known):
    ranked = sorted((row for row in singles if row["gains"]),
                    key=lambda row: (max(row["gains"]), max(row["gains"].values())), reverse=True)
    pairs = {}
    for i, first in enumerate(ranked[:12]):
        for second in ranked[i + 1:12]:
            if first["edits"].keys() & second["edits"].keys():
                continue
            edits = dict(sorted((first["edits"] | second["edits"]).items()))
            if tuple(edits.items()) not in known:
                pairs[f"pair-{len(pairs) + 1}"] = edits
            if len(pairs) == 8:
                return pairs
    return pairs


def pin(label, row, observations):
    movie = floor.movie_for(row["batch"], row["case"])
    folder = OUT / f"fceux-{label}-minimal"
    if not folder.exists():
        subprocess.run([sys.executable, "-B", str(floor.VERIFY), "--movie", str(movie), "--out", str(folder),
                        "--start", str(FIRST), "--end", str(LAST)], cwd=ROOT,
                       env=dict(os.environ, QT_QPA_PLATFORM="minimal", SDL_VIDEODRIVER="dummy"), check=True,
                       stdout=sys.stderr)
    pinned, trace_hash = stairs.pinned(folder, movie, FIRST, LAST)
    assert pinned == observations[row["batch"]][row["case"]]
    assert replays.changed_rows(MOVIE, movie) == sorted(row["edits"])
    proof = dict(row, movie_sha256=floor.digest(movie), pinned_trace_sha256=trace_hash, matching_frames=len(pinned))
    if label == "strongest-carry":
        selected = HERE / "candidates" / f"{label}.fm2"
        selected.parent.mkdir(exist_ok=True)
        shutil.copyfile(movie, selected)
        proof["movie"] = selected.relative_to(HERE).as_posix()
    return proof


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--screen-only", action="store_true", help="run the native screen without pinned replays")
    args = parser.parse_args()
    OUT.mkdir(parents=True, exist_ok=True)
    pinned, trace_hash = controls()
    control = {date: sample(date, ram) for date, ram in pinned.items()}
    bitmap = stairs.movie_pads(MOVIE)
    pads = {date: replays.decode(bitmap[date - 1]) for date in range(FIRST, LAST + 1)}
    single, coupled = schedules(pads)
    cases = {"shelf-single": single | coupled}
    results, observations, runs = {}, {}, {}
    for label in ("shelf-single", "shelf-follow"):
        if label == "shelf-follow":
            known = {tuple(edits.items()) for edits in cases["shelf-single"].values()}
            singles = [row for row in results["shelf-single"] if row["case"] in single]
            cases[label] = follow_cases(singles, known)
        if cases[label]:
            budget = FIRST + (len(cases[label]) + 2) * (LAST - FIRST)
            assert budget + sum(run["counters"]["emulated_frames"] for run in runs.values()) <= 25_000
            observations[label], runs[label] = replays.replay(label, "e311", FIRST, cases[label], budget, pinned)
            results[label] = summarize(label, cases[label], observations[label], control)

    result = [row for batch in results.values() for row in batch]
    assert len(result) <= 290 and sum(run["counters"]["emulated_frames"] for run in runs.values()) <= 25_000
    exact = [row for row in result if row["samples"][6843]["raw"] == 40
             and row["samples"][6843]["separation"] >= 132 and row["samples"][6843]["live"]]
    banked = sorted((row for row in exact if 6843 in row["gains"]),
                    key=lambda row: (row["gains"][6843], row["gains"].get(LAST, 0)), reverse=True)
    transient = sorted((row for row in result if row["gains"]),
                       key=lambda row: (max(row["gains"].values()), max(row["gains"])), reverse=True)
    distinct_transient = next((row for row in transient if row not in banked), None)
    selected = [("strongest-carry", banked[0])] if banked else []
    if distinct_transient:
        selected.append(("transient-lead", distinct_transient))
    pinned_comparisons = [] if args.screen_only else [pin(name, row, observations) for name, row in selected]
    floor.report(OUT / "all-results.json", results)
    report = dict(control_movie_sha256=floor.digest(MOVIE), control_trace_sha256=trace_hash,
                  controls={date: control[date] for date in (FIRST, *DATES)}, batches=runs,
                  single_trials=len(single), coupled_trials=len(coupled), follow_trials=len(cases["shelf-follow"]),
                  full_speed_with_camera=len(exact), best_x16=max(row["samples"][6843]["x16"] for row in exact),
                  banked=len(banked), transient=len(transient), pinned_comparisons=pinned_comparisons,
                  best_transient=transient[:1], best_banked=banked[:1])
    floor.report(OUT / "report.json", report)
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
