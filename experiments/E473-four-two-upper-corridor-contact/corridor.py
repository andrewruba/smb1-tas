#!/usr/bin/env python3
"""Compare the early Y112 shelf jump into the stock NES second brick strip."""

import argparse
from itertools import product
import json
from pathlib import Path
import shutil
import subprocess
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
OUT = ROOT / "local/experiments/E473"
E130 = HERE.parent / "E130-four-two-shelf-descent"
sys.path.insert(0, str(HERE.parent / "E456-four-two-6944-strip-hold"))
import strip_hold as previous

coast, exact, late = previous.coast, previous.exact, previous.late
FIRST, BRIDGE = 6912, 6982
RB, RBA, LB, B = "R.....B.", "R.....BA", ".L....B.", "......B."
SEEDS = {"right": ("early-descent", "j6890-h2-none", 788.0625, 1),
         "left": ("descent", "j6891-h3-left", 788.0, 2)}


def load(path):
    return json.loads(path.read_text())


def seed(key):
    folder, label, x, facing = SEEDS[key]
    prior = OUT.parent / "E130" / f"{folder}-001"
    trace, manifest = prior / "trace.csv", prior / "run.json"
    archived = load(E130 / "evidence.json")["batches"][folder]
    assert coast.digest(manifest) == archived["manifest_sha256"]
    assert coast.digest(trace) == archived["outputs_sha256"]["trace.csv"]
    frames = {f: ram for episode, f, ram in coast.rows(trace) if episode == label and f >= FIRST}
    movie = prior / "candidates" / f"{label}.fm2"
    assert coast.digest(movie) == load(manifest)["candidate_sha256"][movie.name]
    row = coast.pose(FIRST, frames[FIRST])
    assert (row["x"], row["y"], row["speed"], row["state"], row["camera"], row["side_timer"],
            frames[FIRST][0x33], frames[FIRST][0x6FC] & 128) == (x, 112, 40, 0, 676, 0, facing, 0)
    return movie, frames, dict(root=dict(row, facing=facing), trace_sha256=coast.digest(trace),
                               movie_sha256=coast.digest(movie))


def schedules():
    histories = {}
    for launch, hold in product(range(6913, 6930), (*range(1, 9), 10, 12)):
        rows = dict.fromkeys(range(FIRST + 1, BRIDGE + 1), RB)
        rows.update(dict.fromkeys(range(launch, launch + hold), RBA))
        histories[f"j{launch}-a{hold}"] = rows
    assert len(histories) == 170
    return histories


def playback(group, key, plans, run):
    movie, archived, proof = seed(key)
    folder, path = OUT / group, OUT / f"{group}.json"
    if run:
        config = coast.configuration(plans)
        config.update(branch_frame=FIRST, end_frame=BRIDGE,
                      trace_windows=[dict(start_frame=FIRST, end_frame=BRIDGE)],
                      milestones=[dict(id="upper-strip-support", kind="diagnostic", start_frame=6938, end_frame=6954,
                                       when={"0x00ce": 112, "0x001d": 0, "0x000e": 8})])
        config["limits"]["max_emulated_frames"] = FIRST + (len(plans) + 2) * (BRIDGE - FIRST)
        path.write_text(json.dumps(config, indent=2) + "\n")
        subprocess.run([sys.executable, "-B", str(coast.HARNESS), "--movie", str(movie), "--config", str(path),
                        "--out", str(folder)], cwd=ROOT, check=True)
    receipt, trace = load(folder / "run.json"), folder / "trace.csv"
    assert receipt["status"] == "complete" and receipt["counters"]["control_replays"] == 1
    assert receipt["hashes_sha256"]["config"] == coast.digest(path)
    assert receipt["hashes_sha256"]["movie"] == coast.digest(movie)
    assert receipt["outputs_sha256"][trace.name] == coast.digest(trace)
    assert receipt["counters"]["episodes"] == len(plans) + 1
    observed = {label: {} for label in ("baseline", *plans)}
    for label, frame, ram in coast.rows(trace):
        observed[label][frame] = ram
    times = set(range(FIRST, BRIDGE + 1))
    assert all(record.keys() == times and record[FIRST] == archived[FIRST] for record in observed.values())
    baseline = observed.pop("baseline")
    assert all(baseline[f] == ram for f, ram in archived.items() if f in times)
    return observed, dict(source=proof, counters=receipt["counters"], matched_control=len(times & set(archived)),
                          trace_sha256=coast.digest(trace), baseline=outcome(baseline))


def ordinary(ram):
    return tuple(ram[a] for a in (0x75F, 0x75C, 0x770, 0x772, 0x0E, 0xB5)) == (3, 1, 1, 3, 8, 1)


def outcome(samples):
    states = {frame: coast.pose(frame, ram) for frame, ram in samples.items()}
    cap = next((f - 1 for f, ram in samples.items() if ram[0x57] != 40 or not ordinary(ram)), BRIDGE)
    second = next((f for f, r in states.items() if 852 <= r["x"] < 909 and r["y"] == 112
                   and r["state"] == 0 and ordinary(samples[f])), None)
    stop = next((f for f, r in states.items() if 849 <= r["x"] < 909 and 112 <= r["y"] <= 136
                 and r["side_timer"] == 16 and r["speed"] == 0), None)
    held = next((f for f, r in states.items() if stop is not None and f > stop and r["side_timer"] == 1), None)
    return dict(top=states.get(second), first_reset=states.get(stop), held=states.get(held),
                cap_through=cap, bridge=states[BRIDGE], live_bridge=ordinary(samples[BRIDGE]))


def top_order(result):
    top = result["top"]
    return (top["frame"], -top["speed"], -result["bridge"]["x"])


def grid(stage):
    trials = schedules()
    groups, samples, results = {}, {}, {}
    for key in SEEDS:
        snapshots, receipt = playback(key, key, trials, stage == "opening")
        rebuilt = {name: outcome(movie) for name, movie in snapshots.items()}
        groups[key] = receipt
        samples[key], results[key] = snapshots, rebuilt
    assert sum(row["counters"]["emulated_frames"] for row in groups.values()) <= 40_000
    return groups, samples, results


def leading(results):
    pair = [(root, name) for root, group in results.items() for name, row in group.items()
            if row["top"] is not None and row["top"]["frame"] <= 6938]
    if pair:
        return min(pair, key=lambda path: top_order(results[path[0]][path[1]]))
    stronger_hold = [(root, name) for root, group in results.items() for name, row in group.items()
                     if row["first_reset"] and row["first_reset"]["camera"] == 745
                     and row["held"] and row["held"]["x"] - row["held"]["camera"] > 131.75]
    return max(stronger_hold, key=lambda path: results[path[0]][path[1]]["held"]["x"], default=None)


def other(selected, result):
    chosen = schedules()[selected]
    plans = {}
    if result["top"] and result["top"]["frame"] <= 6938:
        for begin, count, follow in product((6936, 6937, 6938), (1, 2, 3), (RB, B)):
            planned = {f: LB for f in range(begin, begin + count)}
            planned.update(dict.fromkeys(range(begin + count, 6944), follow))
            plans[f"brake{begin}-x{count}-b{int(follow == B)}"] = chosen | planned
    elif result["first_reset"] and result["first_reset"]["camera"] == 745:
        frame = result["first_reset"]["frame"]
        for left, after in product((1, 2), (4, 5, 6)):
            masks = dict.fromkeys(range(frame + 1, frame + after), B)
            masks[frame + left] = LB
            plans[f"left{left}-run{after}"] = chosen | masks | dict.fromkeys(range(frame + after, BRIDGE + 1), RB)
    assert len(plans) <= 24
    return plans


def west_departure(top):
    assert top["speed"] == 40 and top["frame"] == 6938
    assert top["x"] >= 852 and top["y"] == 112
    # Give the earliest walking clamp and the strongest allowed brake.
    positive = tuple(range(24, 9, -2))
    start = round(top["x"] * 16) + sum(positive)
    west_edge = 852 * 16 - 1
    west_moves = next(n for n in range(1, 21) if start - n * (n + 1) <= west_edge)
    departure = top["frame"] + len(positive) + west_moves
    return dict(optimistic_brake_speeds=positive, x_at_free_skid=start / 16, west_edge=west_edge / 16,
                first_west_departure=departure, first_deep_probe_at_or_after=departure + 5,
                last_reset_for_cap=6960)


def pin(root, name, recorded, stage):
    movie = OUT / root / "candidates" / f"{name}.fm2"
    path = OUT / f"pin-{root}-{name}"
    retain = HERE / "candidates/early-second-support.fm2"
    for suffix in ("-retry", "-retry2", "-retry3"):
        alternative = path.with_name(path.name + suffix)
        if (alternative / "complete.txt").is_file():
            path = alternative
            break
    if stage == "pin":
        if not (path / "complete.txt").is_file():
            subprocess.run([sys.executable, "-B", str(previous.VERIFY), "--movie", str(movie), "--out", str(path),
                            "--start", str(FIRST), "--end", str(BRIDGE)], cwd=ROOT, check=True)
        retain.parent.mkdir(exist_ok=True)
        shutil.copyfile(movie, retain)
    assert exact.pinned(str(path.relative_to(OUT.parent)), movie) == recorded
    assert coast.digest(retain) == coast.digest(movie)
    reference, _, _ = seed(root)
    plans = schedules()[name]
    for f, (a, b) in enumerate(zip(coast.input_rows(reference), coast.input_rows(movie), strict=True), 1):
        assert a[:2] == b[:2] and a[3:] == b[3:] and b[2] == plans.get(f, a[2])
    return dict(movie_sha256=coast.digest(movie), trace_sha256=coast.digest(path / "trace.csv"),
                matched_native=len(recorded))


def report(stage):
    geometry, tiles = late.controls()
    assert tuple(tiles[(x, 144)] for x in (784, 800, 816, 832, 848, 864, 880, 896)) == (
        0, 192, 192, 0, 0, 192, 193, 192)
    groups, samples, results = grid(stage)
    summary = {}
    for root, records in results.items():
        tops = [(n, r) for n, r in records.items() if r["top"]]
        sample = min(tops, key=lambda item: top_order(item[1])) if tops else None
        stops = [(n, r) for n, r in records.items() if r["first_reset"]]
        by_camera = {}
        for name, row in stops:
            cam = row["first_reset"]["camera"]
            by_camera[cam] = by_camera.get(cam, 0) + 1
        highest_hold = max((row for row in records.values() if row["held"]), key=lambda row: (
            row["held"]["x"] - row["held"]["camera"], row["bridge"]["x"]), default=None)
        summary[root] = dict(earliest=sample, total_top=len(tops), total_stops=len(stops), stop_cameras=by_camera,
                             highest_hold=highest_hold)
    comparison = dict(terrain_cells=geometry["tile_cells"], opening=groups, summary=summary, followup=None)
    selected = leading(results)
    if selected is None:
        return comparison
    root, name = selected
    result = results[root][name]
    comparison["chosen"] = dict(root=root, trial=name, outcome=result)
    if stage == "opening":
        return comparison
    varied = other(name, result)
    extra, receipt = playback("followup", root, varied, stage == "followup")
    assert receipt["counters"]["emulated_frames"] <= 17_700
    comparison["followup"] = dict(receipt=receipt, outcomes={n: outcome(r) for n, r in extra.items()})
    if result["top"] and result["top"]["frame"] == 6938:
        comparison["followup"]["west_runoff_bound"] = west_departure(result["top"])
    if stage in ("pin", "report"):
        comparison["pinned"] = pin(root, name, samples[root][name], stage)
    return comparison


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("opening", "followup", "pin", "report"))
    args = parser.parse_args()
    OUT.mkdir(parents=True, exist_ok=True)
    print(json.dumps(report(args.stage), indent=2, sort_keys=True))
