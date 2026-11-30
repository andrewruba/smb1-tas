#!/usr/bin/env python3
"""Carry the measured stock NES Mario release through ordinary vine and pipe inputs."""

import argparse
from itertools import product
from pathlib import Path
import json
import shutil
import subprocess
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
OUT = ROOT / "local/experiments/E463"
sys.path[:0] = [str(HERE.parent / name) for name in (
    "E461-four-two-stacked-strip-release-phase", "E289-four-two-wide-source-brake")]
import release

coast, carry = release.coast, release.carry
MOVIE = release.HERE / "candidates/release-force.fm2"
E447 = HERE.parent / "E447-four-two-vine-source-composition"
OBSERVER = HERE.parent / "E105-eight-four-nearer-fish/verify.py"
FIRST, END, SHORE, DEADLINE, ROOM = 7004, 7163, 7055, 7160, 7240
RB, RBA = "R.....B.", "R.....BA"


def load(path):
    return json.loads(path.read_text())


def save(path, value):
    path.write_text(json.dumps(value, indent=2, sort_keys=True) + "\n")


def original():
    pinned, sha = carry.pin_samples(MOVIE, release.OUT / "carry-trial-0023")
    proof = load(release.HERE / "evidence.json")["release"]["pinned"]["trial-0023"]
    assert (sha, carry.digest(MOVIE)) == (proof["carry_trace_sha256"], proof["movie_sha256"])
    assert (coast.world_x(pinned[7005]), pinned[7005][0xCE], coast.camera(pinned[7005]),
            pinned[7005][0x57], pinned[7005][0x1D]) == (15565, 153, 841, 40, 0)
    other = E447 / "candidates/vine-source-approach.fm2"
    reference, selected = carry.pin_samples(other, OUT.parent / "E447/fceux-combination")
    benchmark = load(E447 / "evidence.json")["pinned"]
    assert (selected, carry.digest(other)) == (benchmark["trace_sha256"], benchmark["movie_sha256"])
    assert coast.world_x(pinned[SHORE]) + 39 == coast.world_x(reference[SHORE])
    return pinned, dict(e461_trace_sha256=sha, e447_trace_sha256=selected)


def inputs(vine, near, far, near_hold=29, far_hold=18):
    return {frame: (RBA if (vine <= frame < vine + 24 or near <= frame < near + near_hold
                           or far <= frame < far + far_hold) else RB)
            for frame in range(FIRST + 1, END + 1)}


def schedule_id(vine, near, far, near_hold=29, far_hold=18):
    return f"v{vine}-n{near}a{near_hold}-f{far}a{far_hold}"


def initial_plans():
    return {schedule_id(*dates): inputs(*dates)
            for dates in product((7005, 7006), (7061, 7062), (7100, 7101))}


def tile(ram, x, y):
    column = x // 16 % 32
    base = 0x500 if column < 16 else 0x5D0
    return ram[base + column % 16 + y - 32]


def point(frame, ram):
    sample = coast.pose(frame, ram)
    flags = tuple(ram[0x0F:0x15])
    plants = [(ram[0x6E + i] * 256 + ram[0x87 + i], ram[0xCF + i])
              for i, flag in enumerate(flags) if flag and ram[0x16 + i] == 0x0D]
    return dict(sample, vy=carry.signed(ram[0x9F]), pad=ram[0x6FC], plants=plants, slots=flags,
                engine=ram[0x0E], destination=tuple(ram[0x750:0x752]), scroll=ram[0x6FF],
                enemy_offset=ram[0x739], parser_task=ram[0x71F])


def live(ram):
    return tuple(ram[a] for a in (0x75F, 0x75C, 0x770, 0x772, 0x0E, 0xB5)) == (3, 1, 1, 3, 8, 1)


def summarize(rows):
    points = {frame: point(frame, ram) for frame, ram in rows.items()}
    vine = next((f for f, ram in rows.items() if ram[0x398] and ram[0x14] and ram[0x1B] == 47), None)
    first_plant = next((f for f, point in points.items() if any(x == 1352 for x, _ in point["plants"])), None)
    near = next((f for f in range(7069, 7102) if live(rows[f]) and rows[f][0x1D] == 0
                 and rows[f][0xCE] == 112 and 1140 <= points[f]["x"] < 1218), None)
    far = next((f for f in (7100, 7101) if rows[f][0x6FC] & 128 and rows[f - 1][0x1D] == 0
                and rows[f - 1][0xCE] == 112 and live(rows[f]) and points[f]["vy"] < 0), None)
    source = next((f for f in range(7147, 7153) if live(rows[f]) and rows[f][0x1D] == 0
                   and rows[f][0xCE] == 128 and rows[f][0x57] == 40 and 1331 <= points[f]["x"] < 1348), None)
    latch = next((f for f in range(7147, END + 1) if rows[f][0x0E] == 3), None)
    reroute = next((f for f in range(7147, END + 1) if rows[f][0x750:0x752] != bytes((47, 0))), None)
    cap_until = next((f - 1 for f in range(FIRST, END + 1) if rows[f][0x57] != 40 or not live(rows[f])), END)
    dates = {7005, 7027, 7028, SHORE, 7066, 7072, 7099, 7100, 7152, END}
    dates.update(f for f in (vine, first_plant, near, far, source, latch, reroute) if f is not None)
    coin = {f: tile(rows[f], 1008, 128) for f in (7015, 7016, 7017, 7018)}
    return dict(vine=vine, first_source_plant=first_plant, near_top=near, far_jump=far, source_top=source,
                latch=latch, reroute=reroute, cap_until=cap_until, coin_tile=coin,
                points={str(f): points[f] for f in sorted(dates)})


def batch(label, plans, run):
    if not plans:
        return {}, None
    pinned, _ = original()
    folder, config_path = OUT / label, OUT / f"{label}.json"
    if run:
        config = coast.configuration(plans)
        config.update(branch_frame=FIRST, end_frame=END, trace_windows=[dict(start_frame=FIRST, end_frame=END)],
                      milestones=[dict(id="source-top", kind="diagnostic", start_frame=7147, end_frame=7160,
                                        when={"0x00ce": 128, "0x001d": 0, "0x000e": 8})])
        config["limits"]["max_emulated_frames"] = FIRST + (len(plans) + 2) * (END - FIRST)
        save(config_path, config)
        subprocess.run([sys.executable, "-B", str(coast.HARNESS), "--movie", str(MOVIE), "--config", str(config_path),
                        "--out", str(folder)], cwd=ROOT, check=True)
    trace = folder / "trace.csv"
    receipt = load(folder / "run.json")
    assert receipt["status"] == "complete" and receipt["hashes_sha256"]["movie"] == carry.digest(MOVIE)
    assert receipt["hashes_sha256"]["config"] == carry.digest(config_path)
    assert receipt["outputs_sha256"][trace.name] == carry.digest(trace)
    assert receipt["counters"]["episodes"] == len(plans) + 1 and receipt["counters"]["control_replays"] == 1
    rows = {name: {} for name in ("baseline", *plans)}
    for name, frame, ram in coast.rows(trace):
        rows[name][frame] = ram
    assert all(FIRST in episode and episode[FIRST] == pinned[FIRST]
               and set(episode) == set(range(FIRST, END + 1)) for episode in rows.values())
    assert all(rows["baseline"][f] == pinned[f] for f in range(FIRST, SHORE + 1))
    rows.pop("baseline")
    return rows, dict(trace_sha256=carry.digest(trace), matched_control_samples=SHORE - FIRST + 1,
                      counters=receipt["counters"])


def description(label):
    vine, near, far = label.split("-")
    return int(vine[1:]), int(near[1:].split("a")[0]), int(far[1:].split("a")[0])


def score(result):
    return (result["first_source_plant"] is None, result["vine"] is not None, result["source_top"] is not None,
            result["points"]["7152"]["x"])


def followup_plans(results):
    admitted = [label for label, row in results.items() if row["first_source_plant"] is None
                and row["vine"] is not None and row["near_top"] is not None and row["far_jump"] is not None
                and row["cap_until"] >= 7101]
    if not admitted:
        return {}
    dates = description(max(admitted, key=lambda label: score(results[label])))
    return {schedule_id(*dates, *lengths): inputs(*dates, *lengths)
            for lengths in product((28, 29, 30), (17, 18, 19)) if lengths != (29, 18)}


def summarize_grid(stage):
    plans = initial_plans()
    rows, trial_receipt = batch("initial", plans, stage == "initial")
    results = {trial: summarize(tape) for trial, tape in rows.items()}
    if stage == "initial":
        return (plans, rows, results), dict(initial=trial_receipt)
    followup = followup_plans(results)
    extra, receipt = batch("lengths", followup, stage == "lengths")
    return (plans | followup, rows | extra, results | {label: summarize(tape) for label, tape in extra.items()}), dict(
        initial=trial_receipt, lengths=receipt)


def ground_model():
    # The archived strip and source observers import different local model.py files.
    previous = sys.modules.pop("model")
    try:
        import brake
        return brake
    finally:
        sys.modules["model"] = previous


def ground_search(frame, ram, brake):
    x = brake.position(ram)
    gap = x // 16 - coast.camera(ram)
    frontier = {(brake.movement(ram), x): b""}
    hits, layers, checks = {}, {}, 0
    for now in range(frame + 1, DEADLINE + 1):
        next_layer = {}
        for (motion, position), path in frontier.items():
            for after, pad in brake.choices(motion, latch=True):
                checks += 1
                arrived = position + after[0]
                column = arrived // 16
                if column == position // 16 and 1348 <= column <= 1356:
                    hits.setdefault((now, column - gap, arrived, after[1], after[0]), path + bytes((pad,)))
            if now == DEADLINE:
                continue
            for after, pad in brake.choices(motion):
                checks += 1
                arrived = position + after[0]
                if arrived // 16 <= 1356 and brake.pace_possible(after[0], arrived, DEADLINE - now):
                    next_layer.setdefault((after, arrived), path + bytes((pad,)))
        assert len(next_layer) <= 160_000 and checks <= 1_500_000
        layers[now] = len(frontier)
        frontier = next_layer
    ranked = sorted(hits)
    per_date = {}
    for hit in ranked:
        per_date.setdefault(hit[0], hit)
    selected = list(per_date.values())
    selected.extend(hit for hit in ranked if hit not in per_date.values())
    leaders = [dict(frame=date, camera=camera, x=x16 / 16, force=force, speed=speed,
                    pads=[brake.fm2(p) for p in hits[(date, camera, x16, force, speed)]])
               for date, camera, x16, force, speed in selected[:6]]
    return dict(checks=checks, layers=layers, hits=len(hits), leaders=leaders)


def source_key(ram, brake):
    return (brake.position(ram), brake.movement(ram), tuple(ram[a] for a in
            (0xCE, 0x9F, 0x433, 0x416, 0x785, 0x739, 0x71F, 0x750, 0x751)),
            tuple(ram[a:a + 6] for a in (0x0F, 0x16, 0x6E, 0x87, 0xCF)))


def mouth(grid, stage):
    plans, rows, results = grid
    brake = ground_model()
    roots, notes, cases = {}, {}, {}
    eligible = (label for label, row in results.items()
                if row["vine"] is not None and row["first_source_plant"] is None
                and row["source_top"] is not None and row["cap_until"] >= 7152)
    for label in eligible:
        frame = results[label]["source_top"]
        ram = rows[label][frame]
        roots.setdefault((frame, source_key(ram, brake)), (label, frame, ram))
    for label, frame, ram in list(roots.values())[:2]:
        trial = ground_search(frame, ram, brake)
        notes[label] = dict(root=point(frame, ram), **trial)
        for index, lead in enumerate(trial["leaders"]):
            name = f"{label}-down{index}"
            edits = dict(zip(range(frame + 1, lead["frame"] + 1), lead["pads"], strict=True))
            cases[name] = plans[label] | edits
    actual_rows, batch_receipt = batch("mouth", cases, stage == "mouth")
    actual = {}
    for name, trial in actual_rows.items():
        label, index = name.split("-down")
        model = notes[label]
        lead = model["leaders"][int(index)]
        original_frame = model["root"]["frame"]
        assert all(trial[f] == rows[label][f] for f in range(FIRST, original_frame + 1))
        actual[name] = summarize(trial)
        observe = actual[name]
        landed = observe["points"].get(str(observe["latch"]))
        observe["matches_latch"] = bool(landed and (observe["latch"], landed["x"], landed["camera"], landed["scroll"])
                                       == (lead["frame"], lead["x"], lead["camera"], 0))
    return actual_rows, actual, dict(distinct_roots=len(roots), searched=notes, native=batch_receipt)


def compact_point(result):
    peak = {}
    for field in ("vine", "first_source_plant", "near_top", "far_jump", "source_top", "latch", "reroute", "cap_until"):
        peak[field] = result[field]
    for date in (7055, 7152, 7163):
        chosen = result["points"][str(date)]
        peak[str(date)] = {key: chosen[key] for key in ("x", "y", "speed", "camera", "destination")}
    return peak


def pinned(candidate, movie, rows, stage, latch, retain=False):
    path = OUT / f"pin-{candidate}"
    retained = HERE / "candidates/stacked-shore-cap.fm2"
    last = ROOM if latch else END
    if stage == "pin" and not (path / "complete.txt").is_file():
        subprocess.run([sys.executable, "-B", str(OBSERVER), "--movie", str(movie), "--out", str(path),
                        "--start", str(FIRST), "--end", str(last)], cwd=ROOT, check=True)
    if stage == "pin" and retain:
        retained.parent.mkdir(exist_ok=True)
        shutil.copyfile(movie, retained)
    observed, sha = carry.pin_samples(movie, path)
    assert len(observed) == last - FIRST + 1 and all(observed[f] == ram for f, ram in rows.items())
    if retain:
        assert carry.digest(retained) == carry.digest(movie)
    parent_inputs, potential = coast.input_rows(MOVIE), coast.input_rows(movie)
    changed = []
    for f, (a, b) in enumerate(zip(parent_inputs, potential, strict=True), 1):
        assert a[:2] == b[:2] and a[3:] == b[3:]
        if a[2] != b[2]:
            assert FIRST < f <= END
            changed.append(f)
    first_room = next((f for f in range(END + 1, last + 1) if observed[f][0x0E] == 7), None)
    return dict(label=candidate, movie_sha256=carry.digest(movie), trace_sha256=sha, samples=len(observed),
                matched_native=len(rows), edits=len(changed),
                actual_room=point(first_room, observed[first_room]) if first_room is not None else None,
                descent={str(f): point(f, observed[f]) for f in (7160, 7163, 7190, 7210) if f <= last})


def pace_comparison(variant):
    trace = OUT.parent / "E447/composition-001/trace.csv"
    receipt = load(E447 / "evidence.json")["first_batch"]
    benchmark = {f: ram for label, f, ram in coast.rows(trace) if label == "vine-and-source-jumps"}
    assert carry.digest(trace) == receipt["trace_sha256"]
    start, end = FIRST + 1, 7153
    shifted = [coast.world_x(variant[f]) - coast.world_x(benchmark[f - 1]) for f in range(start, end + 1)]
    assert all(coast.world_x(variant[f]) - coast.world_x(variant[f - 1]) == 40 and live(variant[f])
               and variant[f][0x57] == 40 for f in range(start, end + 1))
    return dict(archive_trace_sha256=receipt["trace_sha256"], shifted_samples=len(shifted),
                shifted_delta_sixteenths=[min(shifted), max(shifted)], last_shifted_date=end,
                same_date_7152_sixteenths=coast.world_x(variant[7152]) - coast.world_x(benchmark[7152]),
                e447_7152=point(7152, benchmark[7152]), e461_7152=point(7152, variant[7152]))


def summarize_all(stage, grid, receipts):
    _, plans_by_name, results = grid
    rows, actual, comparison = mouth(grid, stage)
    report = dict(controls=original()[1], grid={name: compact_point(row) for name, row in results.items()},
                  by_batch=receipts, mouth=comparison,
                  outcomes={name: compact_point(row) | {"matches_latch": row["matches_latch"]}
                            for name, row in actual.items()})
    total = sum(batch["counters"]["emulated_frames"] for batch in [*receipts.values(), comparison["native"]] if batch)
    assert total <= 28_000
    report["total_native_advances"] = total
    qualifying = [name for name, row in results.items() if row["vine"] is not None and row["source_top"] is not None
                  and row["first_source_plant"] is None]
    if qualifying:
        capped = max(qualifying, key=lambda name: score(results[name]))
        group = "initial" if capped in initial_plans() else "lengths"
        report["capped"] = dict(label=capped, outcome=results[capped],
                                pace_comparison=pace_comparison(plans_by_name[capped]))
        if stage in ("pin", "report"):
            report["capped"]["pinned"] = pinned(capped, OUT / group / "candidates" / f"{capped}.fm2",
                                                plans_by_name[capped], stage, False, retain=True)
    latches = {name: row for name, row in actual.items() if row["latch"] is not None}
    preserved = {name: row for name, row in latches.items() if row["reroute"] is None}
    if latches:
        candidates = preserved or latches
        winner = min(candidates, key=lambda name: (candidates[name]["latch"], candidates[name]["points"]
                     [str(candidates[name]["latch"])]["camera"], -candidates[name]["points"]
                     [str(candidates[name]["latch"])]["x"]))
        group, observations, chosen = "mouth", rows[winner], latches[winner]
        report["selected"] = dict(label=winner, outcome=chosen)
        if stage in ("pin", "report"):
            report["pinned"] = pinned(winner, OUT / group / "candidates" / f"{winner}.fm2", observations, stage, True)
    return report


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("initial", "lengths", "mouth", "pin", "report"))
    stage = parser.parse_args().stage
    OUT.mkdir(parents=True, exist_ok=True)
    grid, receipts = summarize_grid(stage)
    result = dict(grid=grid[2], receipts=receipts) if stage in ("initial", "lengths") else summarize_all(
        stage, grid, receipts)
    print(json.dumps(result, sort_keys=True, indent=2))
