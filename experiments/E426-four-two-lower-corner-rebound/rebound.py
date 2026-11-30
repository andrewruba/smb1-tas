#!/usr/bin/env python3
"""Observe a stock Small Mario landing after the first lower-corner bump."""

import argparse
from collections import defaultdict
import csv
import importlib.util
from itertools import product
import json
from pathlib import Path
import subprocess
import sys


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
LOCAL = ROOT / "local/experiments"
OUT = LOCAL / "E426"
REFERENCE = HERE.parent / "E400-four-two-west-pipe-lip-jump/floor.py"
spec = importlib.util.spec_from_file_location("rebound_gameplay", REFERENCE)
floor = importlib.util.module_from_spec(spec)
spec.loader.exec_module(floor)
stairs = floor.stairs
floor.OUT = stairs.OUT = OUT
SOURCE, SOURCE_TRACE = floor.SOURCE, floor.PILOT
FIRST, OPEN_END, LAST = 6766, 6792, 6843
FIRST_LAND, LAST_LAND = 6782, 6787
TARGET_X, TARGET_GAP = 564.125, 132
RECOVERY_BUDGET, RECOVERY_CASES = 45_000, 384
R, L, B, A = 1, 2, 64, 128
RB, LB, LR = R | B, L | B, R | L | B


def tile(ram, x, y):
    column = x // 16 % 32
    bank = 0x500 if column < 16 else 0x5D0
    return ram[bank + column % 16 + y - 32]


def summary(date, ram):
    item = floor.describe(date, ram)
    camera = ram[0x71A] * 256 + ram[0x71C]
    return dict(item, camera=camera, separation=int(item["x"]) - camera, block_timer=ram[0x784],
                brick_448=tile(ram, 448, 144), status=ram[0x756], engine=ram[0x0E])


def near_landing(date, ram):
    return (FIRST_LAND <= date <= LAST_LAND and ram[0xCE] == 144 and ram[0x1D] == 0
            and ram[0x0E] == 8 and ram[0x754] == 1 and stairs.pose(ram).x >= 464 * 16)


def support_key(date, ram):
    return tuple(value for key, value in summary(date, ram).items() if key != "pad"), ram[0xD] & A


def controls():
    current, trace = stairs.pinned(SOURCE_TRACE, SOURCE, FIRST, LAST)
    earlier_movie = HERE.parent / "E137-four-two-earlier-corner/candidates/earlier-head-contact.fm2"
    earlier, earlier_sha = stairs.pinned(LOCAL / "E137/fceux-head-001", earlier_movie, 6777, 6785)
    start = summary(FIRST, current[FIRST])
    assert (start["x"], start["y"], start["raw"], start["cache"], start["camera"]) == (423.0625, 176, 40, 40, 311)
    bump = summary(6778, earlier[6778])
    assert (bump["x"], bump["y"], bump["vy"], bump["y_force"], bump["y_fraction"]) == (453.0, 140, 0, 64, 96)
    assert bump["brick_448"] == 0x23 and summary(6777, earlier[6777])["brick_448"] != 0x23
    assert all(tile(earlier[6778], 480, y) == 0x52 for y in (144, 160, 176, 192))
    assert all(tile(earlier[6778], 464, y) == 0 for y in (144, 160, 176))
    return current, dict(source_sha256=floor.digest(SOURCE), source_trace_sha256=trace, start=start,
                         earlier_sha256=floor.digest(earlier_movie), earlier_trace_sha256=earlier_sha,
                         earlier_bump=bump, earlier_side=summary(6785, earlier[6785]))


def first_schedules():
    original = stairs.movie_pads(SOURCE)
    policies = (("steady", {}), ("coast", {6783: B}), ("brake", {6783: LB}),
                ("two-left", {6783: LB, 6784: LB}))
    used, trials = set(), []
    for launch, held in product((6772, 6771, 6773), (11, 8, 9, 10, 12)):
        for kind, alternate in policies:
            pads = {f: alternate.get(f, RB) | (A if launch <= f < launch + held else 0)
                    for f in range(FIRST + 1, OPEN_END + 1)}
            identity = tuple(pads.values())
            if identity in used:
                continue
            used.add(identity)
            trials.append(stairs.edited_trial(f"j{launch}-a{held}-{kind}", pads, original))
    assert 0 < len(trials) <= 64
    return trials


def archive_overlap():
    folder = LOCAL / "E137/corner-001"
    receipt = floor.load(folder / "run.json")
    path = folder / "trace.csv"
    assert receipt["status"] == "complete" and receipt["counters"]["control_replays"] == 1
    assert floor.digest(path) == receipt["outputs_sha256"][path.name]
    observed, examples = set(), []
    with path.open(newline="") as stream:
        for row in csv.DictReader(stream):
            date = int(row["frame"])
            if not FIRST_LAND <= date <= LAST_LAND:
                continue
            ram = bytes.fromhex(row["ram_hex"])
            if near_landing(date, ram):
                key = tuple(summary(date, ram).values())
                if key not in observed and len(examples) < 5:
                    examples.append(dict(episode=row["episode_id"], sample=summary(date, ram)))
                observed.add(key)
    return dict(trace_sha256=receipt["outputs_sha256"][path.name], distinct_supports=len(observed), examples=examples)


def earlier_scout_overlap(opened, grouped):
    known = {}
    for root in opened["roots"]:
        case, date = root["case"], root["footing"]["frame"]
        known[support_key(date, grouped[case][date])] = case
    found, trace_hashes = defaultdict(set), []
    for folder in sorted((LOCAL / "E344").glob("scout-[0-9][0-9]")):
        receipt = floor.load(folder / "run.json")
        path = folder / "trace.csv"
        trace_hash = floor.digest(path)
        assert receipt["status"] == "complete" and receipt["hashes_sha256"]["movie"] == floor.digest(SOURCE)
        assert trace_hash == receipt["outputs_sha256"][path.name]
        trace_hashes.append(trace_hash)
        for row in stairs.rows(path):
            date = int(row["frame"])
            if not FIRST_LAND <= date <= LAST_LAND:
                continue
            ram = bytes.fromhex(row["ram_hex"])
            if near_landing(date, ram):
                name = known.get(support_key(date, ram))
                if name:
                    found[name].add(row["episode_id"])
    assert len(trace_hashes) == 4
    return dict(trace_sha256=trace_hashes, matches={key: sorted(value) for key, value in sorted(found.items())})


def open_route():
    control, proof = controls()
    trials = first_schedules()
    grouped = stairs.run_native("opening", SOURCE, FIRST, OPEN_END, trials, 9_000)
    folder = OUT / "opening-001"
    receipt = floor.load(folder / "run.json")
    assert stairs.trace(folder / "trace.csv", FIRST, OPEN_END, "baseline") == {date: control[date] for date in range(FIRST, OPEN_END + 1)}
    roots, groups = [], set()
    counts = dict(bumped=0, y144=0, early_bump_and_support=0)
    for case, samples in grouped.items():
        bump = next((date for date, ram in samples.items() if tile(ram, 448, 144) == 0x23 and ram[0x784]), None)
        footing = next((date for date, ram in samples.items() if near_landing(date, ram)), None)
        counts["bumped"] += bump is not None
        counts["y144"] += footing is not None
        if bump is None or footing is None or bump >= footing:
            continue
        counts["early_bump_and_support"] += 1
        pose = summary(footing, samples[footing])
        key = support_key(footing, samples[footing])
        if key not in groups:
            groups.add(key)
            roots.append(dict(case=case, bump=summary(bump, samples[bump]), footing=pose,
                              previous_a=bool(samples[footing][0xD] & A)))
    roots.sort(key=lambda s: (s["footing"]["frame"], -s["footing"]["cache"], -s["footing"]["x"], s["case"]))
    primary = {date: summary(date, grouped["j6772-a11-steady"][date]) for date in (6778, 6779, 6783, 6784, 6785, 6786)}
    result = dict(proof=proof, coverage=receipt["counters"], archive=archive_overlap(), counts=counts, primary=primary, roots=roots)
    return result, grouped


def movie_changes(movie):
    original, candidate = [path.read_text().splitlines() for path in (SOURCE, movie)]
    assert len(original) == len(candidate)
    changed, frame = [], 0
    for before, after in zip(original, candidate):
        if not before.startswith("|"):
            assert before == after
            continue
        frame += 1
        old, new = before.split("|"), after.split("|")
        assert old[:2] == new[:2] and old[3:] == new[3:]
        if old[2] != new[2]:
            assert FIRST < frame <= LAST
            changed.append(frame)
    return changed


def recovery_schedules(root, movie, count):
    opened = root["footing"]["frame"]
    original = stairs.movie_pads(movie)
    complete, seen = [], set()
    ordinary = list(product((1, 2, 3), range(1, 14), ("right", "coast", "left")))
    extras = list(product((1, 2, 3), (1, 4, 7, 10, 13), ("both", "left-two")))
    for delay, held, style in ordinary + extras:
        if delay == 1 and root["previous_a"]:
            continue
        launch = opened + delay
        directions = {
            "right": (), "coast": (B,), "left": (LB,), "both": (LR,), "left-two": (LB, LB),
        }[style]
        pads = {date: RB | (A if launch <= date < launch + held else 0)
                for date in range(opened + 1, LAST + 1)}
        for date, direction in enumerate(directions, start=launch):
            pads[date] = pads[date] & A | direction
        identity = tuple(pads.values())
        if identity in seen:
            continue
        seen.add(identity)
        complete.append(stairs.edited_trial(f"d{delay}-a{held}-{style}", pads, original))
        if len(complete) == count:
            break
    return complete


def replay_recoveries(label, movie, opened, trials, budget):
    folder = OUT / f"{label}-001"
    endpoint = dict(id="running-at-horizon", kind="diagnostic", start_frame=LAST, end_frame=LAST,
                    when={"0x0057": 40, "0x000e": 8})
    config = dict(schema_version=2, branch_frame=opened, end_frame=LAST, trials=trials, milestones=[endpoint],
                  references={}, continuations=[], trace_windows=[dict(start_frame=opened, end_frame=LAST)],
                  limits=dict(max_episodes=len(trials) + 1, max_emulated_frames=budget))
    stairs.validate_config(config, stairs.h.read_movie(movie)[3])
    config_path = OUT / f"{label}.json"
    if not folder.exists():
        floor.report(config_path, config)
        subprocess.run([sys.executable, "-B", str(ROOT / "scripts/try_inputs_v2.py"), "--movie", str(movie),
                        "--config", str(config_path), "--out", str(folder), "--timeout", "180"],
                       cwd=ROOT, check=True, stdout=sys.stderr)
    receipt = floor.load(folder / "run.json")
    path = folder / "trace.csv"
    hashes, counters = receipt["hashes_sha256"], receipt["counters"]
    runtime = floor.load(ROOT / "toolchain.json")
    assert receipt["status"] == "complete" and receipt["config"] == config
    assert hashes["movie"] == floor.digest(movie) and hashes["config"] == floor.digest(config_path)
    assert hashes["runner"] == floor.digest(ROOT / runtime["nesl"]["executable_path"])
    assert hashes["rom"] == runtime["baseline"]["rom_file_sha256"]
    assert counters["control_replays"] == 1 and counters["episodes"] == len(trials) + 1
    assert floor.digest(path) == receipt["outputs_sha256"][path.name]
    grouped = defaultdict(dict)
    for row in stairs.rows(path):
        grouped[row["episode_id"]][int(row["frame"])] = bytes.fromhex(row["ram_hex"])
    assert set(grouped) == {"baseline"} | {trial["id"] for trial in trials}
    assert all(list(samples) == list(range(opened, LAST + 1)) for samples in grouped.values())
    assert all(samples[opened] == grouped["baseline"][opened] for samples in grouped.values())
    return grouped, dict(counters=counters, trace_sha256=receipt["outputs_sha256"][path.name],
                         config_sha256=hashes["config"], movie_sha256=hashes["movie"])


def sequel(opening, opened_traces):
    roots = opening["roots"][:4]
    if not roots:
        return dict(recoveries=[], counts=dict(schedules=0, emulated_frames=0, joint=0))
    rows, receipts, checks = [], [], {}
    for index, root in enumerate(roots, 1):
        date = root["footing"]["frame"]
        movie = floor.movie_for("opening", root["case"])
        budget = RECOVERY_BUDGET // len(roots)
        count = min(RECOVERY_CASES // len(roots), (budget - date) // (LAST - date) - 1)
        trials = recovery_schedules(root, movie, count)
        label = f"recovery-{index}"
        native, receipt = replay_recoveries(label, movie, date, trials, budget)
        assert all(native["baseline"][frame] == ram for frame, ram in opened_traces[root["case"]].items() if frame >= date)
        receipts.append(dict(label=label, opening=root["case"], **receipt))
        for trial in trials:
            name = trial["id"]
            trace = native[name]
            launch = date + int(name.split("-", 1)[0][1:])
            settled = [summary(frame, ram) for frame, ram in trace.items()
                       if frame > launch and ram[0x1D] == 0 and ram[0xCE] in (112, 128)]
            last = summary(LAST, trace[LAST])
            gate = last["x"] >= TARGET_X and last["separation"] >= TARGET_GAP and last["raw"] == 40
            rows.append(dict(label=label, opening=root["case"], case=name, impulse=summary(launch, trace[launch]),
                             support=settled[0] if settled else None, final=last, joint=gate))
            checks[label, name] = trace
    total_frames = sum(item["counters"]["emulated_frames"] for item in receipts)
    assert len(rows) <= RECOVERY_CASES and total_frames <= RECOVERY_BUDGET

    paced = lambda row: (row["final"]["x"], row["final"]["separation"], row["final"]["raw"])
    gap = lambda row: (row["final"]["separation"], row["final"]["x"], row["final"]["raw"])
    joint = sorted((row for row in rows if row["joint"]), key=paced, reverse=True)
    useful = joint[0] if joint else max((row for row in rows if row["support"] and row["final"]["raw"] == 40),
                                       key=paced, default=max(rows, key=paced))
    primary_name = "j6772-a11-steady"
    primary = floor.movie_for("opening", primary_name)
    first_trace, first_hash = floor.pin(primary, "fceux-opening-001", FIRST, LAST)
    assert all(first_trace[frame] == ram for frame, ram in opened_traces[primary_name].items())
    useful_movie = floor.movie_for(useful["label"], useful["case"])
    useful_trace, useful_hash = floor.pin(useful_movie, "fceux-recovery-001", FIRST, LAST)
    assert all(useful_trace[frame] == ram for frame, ram in checks[useful["label"], useful["case"]].items())
    return dict(receipts=receipts, counts=dict(schedules=len(rows), emulated_frames=total_frames,
                joint=len(joint), higher_supports=sum(row["support"] is not None for row in rows)),
                fastest=max(rows, key=paced), widest=max(rows, key=gap), selected=useful, joint=joint,
                pin=dict(opening_movie_sha256=floor.digest(primary), opening_trace_sha256=first_hash,
                         opening_changes=movie_changes(primary), opening_compared_samples=len(opened_traces[primary_name]),
                         selected_movie_sha256=floor.digest(useful_movie), selected_trace_sha256=useful_hash,
                         selected_changes=movie_changes(useful_movie),
                         selected_compared_samples=len(checks[useful["label"], useful["case"]]),
                         selected_first_support=summary(6784, useful_trace[6784])), recoveries=rows)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("open", "rebound", "report"))
    args = parser.parse_args()
    report, native = open_route()
    floor.report(OUT / "opening-receipt.json", report)
    if args.stage != "open":
        follow = sequel(report, native)
        floor.report(OUT / "recovery-receipt.json", follow)
        follow = {key: value for key, value in follow.items() if key != "recoveries"}
        if args.stage == "report":
            report = dict(opening=report, earlier_scout=earlier_scout_overlap(report, native), recovery=follow)
        else:
            report = follow
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
