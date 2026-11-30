#!/usr/bin/env python3
"""Compare late source-pipe contacts in the plant-free NES Mario route."""

import argparse
from collections import Counter
from functools import cache
import importlib.util
from itertools import product
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
OUT = ROOT / "local/experiments/E450"
E447 = HERE.parent / "E447-four-two-vine-source-composition"
MOVIE = E447 / "candidates/vine-source-approach.fm2"
BRANCH, DESCENT, GATE, END = 7099, 7140, 7160, 7163
PIXEL, CAP, MOUTH, CAMERA = 16, 40, 1348 * 16, 1216


def module(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    result = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(result)
    return result


recovery = module("ordered_source_pipe", HERE.parent / "E351-four-two-fast-source-recovery/recovery.py")
carry = recovery.carry
carry.OUT = OUT
BRAKES = ((), ((7146, 7146, carry.BRAKE),), ((7148, 7148, carry.BRAKE),), ((7148, 7148, carry.BOTH),))


def unbraked_control():
    first_movie = HERE.parent / "E441-four-two-west-lift-contact/candidates/lift-fast-shore.fm2"
    second_movie = HERE.parent / "E445-four-two-fast-shore-carry/candidates/fast-shore-source-approach.fm2"
    first, _ = carry.pin_samples(first_movie, carry.LOCAL / "E441/fceux-earlier-thin-strip-a6-on-6970-left-prep")
    second, _ = carry.pin_samples(second_movie, carry.LOCAL / "E445/fceux-source-lead-retry")
    assert first[7044] == second[7044]
    return {f: (first if f <= 7044 else second)[f] for f in range(7004, END + 1)}, second_movie


def controls():
    evidence = carry.load(E447 / "evidence.json")
    directory = carry.LOCAL / "E447"
    pinned, sha = carry.pin_samples(MOVIE, directory / "fceux-combination")
    assert evidence["pinned"]["trace_sha256"] == sha
    assert evidence["pinned"]["movie_sha256"] == carry.digest(MOVIE)
    directory /= "composition-001"
    run = carry.load(directory / "run.json")
    trace = directory / "trace.csv"
    settings = carry.load(ROOT / "toolchain.json")
    assert run["status"] == "complete" and run["counters"]["control_replays"] == 1
    assert carry.digest(trace) == evidence["first_batch"]["trace_sha256"] == run["outputs_sha256"][trace.name]
    assert run["hashes_sha256"]["rom"] == settings["baseline"]["rom_file_sha256"]
    parent, parent_movie = unbraked_control()
    assert carry.digest(parent_movie) == run["hashes_sha256"]["movie"]
    unbraked, control = {}, {}
    for label, date, ram in carry.observed(directory):
        if label == "vine-and-source-jumps":
            unbraked[date] = ram
        elif label == "baseline":
            control[date] = ram
    assert control == parent
    assert all(unbraked[f] == pinned[f] for f in range(BRANCH, 7149))
    assert recovery.state(pinned[BRANCH])[:5] == (19364, 1079, 40, 1, 0)
    assert recovery.vstate(pinned[BRANCH])[0] == 112 and pinned[BRANCH][0x1D] == 0
    assert recovery.state(pinned[DESCENT])[:5] == (21004, 1181, 40, 1, 0)
    assert recovery.state(unbraked[7152])[:5] == (21484, 1211, 40, 1, 0)
    assert all(not item[0x3A1] and not item[0x723] and not item[0x785]
               and recovery.carry.x16(item) // PIXEL - recovery.carry.camera(item) == 131
               for f, item in unbraked.items() if BRANCH <= f <= GATE)
    for name, expected in recovery.audit.GAME_SOURCE.items():
        assert recovery.carry.digest(recovery.audit.GAME_DIR / name) == expected
    return pinned, unbraked, sha


def point(date, ram):
    pose = carry.pose(date, ram)
    names = ("frame", "x", "y", "y_speed", "speed", "camera", "separation", "timer", "destination", "scroll", "engine")
    return {name: pose[name] for name in names} | {"x16": carry.x16(ram)}


def lookahead(raw, remaining):
    return recovery.future_reach(max(raw, 0), remaining)


@cache
def foot_reach(raw, remaining):
    if not remaining:
        return 0
    speed = min(CAP, raw + 2)
    normal = speed + foot_reach(speed, remaining - 1)
    if remaining == 1:
        return normal
    return max(normal, PIXEL + foot_reach(0, remaining - 1))


def reset_bounds(start):
    west, east = {}, {}
    # The fastest possible eastward correction drops to walking cap, brakes by
    # two units until cached speed 10, skids to zero, then adds one pixel.
    east_cost = sum(CAP - speed for speed in (*range(24, 9, -2), 0)) - PIXEL
    for frame in range(BRANCH + 1, GATE):
        cap_x = start + CAP * (frame - BRANCH)
        reach = foot_reach(0, GATE - frame)
        west[frame] = cap_x - PIXEL + reach
        east[frame] = cap_x - east_cost + reach
    first = min(frame for frame, x in west.items() if x >= MOUTH)
    best_east = max(east, key=east.get)
    return dict(earliest_west_reset=first, prior_west_best_x16=west[first - 1],
                earliest_west_best_x16=west[first], east_loss_x16=east_cost,
                best_east_reset=best_east, best_east_x16=east[best_east])


def model(pinned, unbraked):
    root = recovery.state(pinned[DESCENT])
    tiles = recovery.terrain(pinned[DESCENT])
    assert all(recovery.terrain(unbraked[f]) == tiles for f in range(DESCENT, GATE + 1))
    assert all(tiles[x, y] == 0 for x, y in product((1312, 1328), range(48, 208, 16)))
    assert [tiles[(x, 160)] for x in recovery.COLUMNS] == [0, 0, 0x10, 0x11]
    collision = recovery.collision_model(tiles)
    pairs = [recovery.check_pair(unbraked[f - 1], unbraked[f], collision) for f in range(DESCENT + 1, GATE + 1)]
    assert all(shove == 0 for shove, _ in pairs)

    start = recovery.carry.x16(pinned[BRANCH])
    stops = {}
    for frame in range(BRANCH + 1, GATE + 1):
        after = start + CAP * (frame - BRANCH) - PIXEL
        stops[frame] = after + lookahead(0, GATE - frame)
    first = min(f for f in stops if stops[f] >= MOUTH)

    recovery.FIRST = DESCENT
    recovery.MAX_ADVANCES = 3_000_000
    ordered = recovery.screen({root: "E447"}, collision)
    recovery.MAX_ADVANCES = 9_000_000
    generous = recovery.future_reach
    recovery.future_reach = foot_reach
    try:
        completed = recovery.screen({root: "E447"}, collision)
    finally:
        recovery.future_reach = generous
    return dict(earliest_relaxed_reset=first, prior_reset_max_x16=stops[first - 1],
                earliest_reset_max_x16=stops[first],
                matched_playback_pairs=len(pairs), ordered_initial=ordered,
                terminal_reset_bound=reset_bounds(start), ordered_terminal=completed)


def schedules():
    return [(f"jump-{launch}-{hold}-brake-{brake}", carry.route(BRANCH, END, ((launch, hold),), BRAKES[brake]))
            for launch, hold, brake in product(range(7100, 7104), range(9, 25), range(len(BRAKES)))]


def inspect(cases, movies):
    best_safe, useful, held_approaches, first_resets = None, [], [], Counter()
    imported = movies["jump-7100-18-brake-0"]
    for name, trace in movies.items():
        fresh = None
        for date, data in trace.items():
            if not recovery.carry.live(data):
                continue
            if data[0x785] == 16 and fresh is None:
                fresh = point(date, data)
                first_resets[date] += 1
            if not 7145 <= date <= GATE or data[0x750:0x752] != bytes((47, 0)):
                continue
            pose = point(date, data)
            if pose["camera"] > CAMERA:
                continue
            sample = pose | {"case": name}
            if best_safe is None or sample["x16"] > best_safe["x16"]:
                best_safe = sample
            if pose["separation"] >= 132:
                held_approaches.append(sample)
                if pose["x16"] + lookahead(pose["speed"], GATE - date) >= MOUTH:
                    useful.append(sample)
    ranks = lambda pose: (pose["x16"], pose["speed"], -pose["camera"])
    best_held = max(held_approaches, key=ranks, default=None)
    return dict(restored_changes=len(cases), inherited_unbraked=point(7152, imported[7152]),
                first_resets=dict(sorted(first_resets.items())), best_safe=best_safe,
                best_gap132=best_held, useful_held_approaches=useful)


def original_buttons():
    _, lines, indices, _ = carry.fm2.read_movie(MOVIE)
    return tuple(lines[indices[f - 1]].split(b"|")[2].decode() for f in range(7149, END + 1))


def boundary_schedules(original):
    legal = ("........", "R.......", ".L......", "RL......", carry.NEUTRAL, carry.RIGHT, carry.BRAKE, carry.BOTH)
    cases = []
    for date, pad in product(range(7149, 7158), legal):
        index = date - 7149
        if pad != original[index]:
            cases.append((f"f{date}-{legal.index(pad)}", original[:index] + (pad,) + original[index + 1:]))
    return cases


def pin_boundary(label, expected, report):
    movie = OUT / report["batch"] / "candidates" / (label + ".fm2")
    assert carry.digest(movie) == report["candidates"][movie.name]
    folder = OUT / "fceux-boundary"
    if not folder.exists():
        verify = HERE.parent / "E105-eight-four-nearer-fish/verify.py"
        subprocess.run([sys.executable, "-B", str(verify), "--movie", str(movie), "--out", str(folder),
                        "--start", "7148", "--end", str(END)], cwd=ROOT, check=True, stdout=sys.stderr,
                       env=dict(os.environ, QT_QPA_PLATFORM="minimal", SDL_VIDEODRIVER="dummy"))
    pinned, sha = carry.pin_samples(movie, folder)
    assert pinned == expected
    selected = HERE / "candidates/boundary-sixteenth.fm2"
    selected.parent.mkdir(exist_ok=True)
    shutil.copyfile(movie, selected)
    return dict(movie=selected.relative_to(HERE).as_posix(), movie_sha256=carry.digest(movie),
                trace_sha256=sha, matched_samples=len(expected))


def boundary_grid(batch_name, limit, cases, pinned):
    job = carry.job_for(MOVIE, 7148, END, cases, ((7148, END),))
    assert job["limits"]["max_emulated_frames"] <= limit
    rows, receipt = carry.batch(batch_name, MOVIE, job, True)
    assert rows.pop("baseline") == {f: pinned[f] for f in range(7148, END + 1)}
    return rows, receipt


def nearby_pairs(original, singles):
    by_name = dict(singles)
    seen, pairs = set(), []
    for name in ("f7152-6", "f7149-1"):
        pivot = by_name[name]
        edits = [(i, pad) for i, pad in enumerate(pivot) if pad != original[i]]
        assert len(edits) == 1
        i, pad = edits[0]
        for variant, other in singles:
            if other[i] != original[i]:
                continue
            movie = other[:i] + (pad,) + other[i + 1:]
            if movie not in seen:
                pairs.append((f"pair-{name}-{variant}", movie))
                seen.add(movie)
    assert len(pairs) <= 112
    return pairs


def closest_boundary(rows):
    earliest, selected = None, None
    best = None
    matches = []
    for label, samples in rows.items():
        for date in range(7149, 7160):
            ram = samples[date]
            if carry.camera(ram) > CAMERA or not carry.live(ram) or ram[0x750:0x752] != bytes((47, 0)):
                continue
            if best is None or carry.x16(ram) > best["x16"]:
                best = point(date, ram) | {"case": label}
            if carry.x16(ram) != MOUTH - 1 or carry.camera(ram) != CAMERA:
                continue
            matches.append((label, date))
            if earliest is None or date < earliest:
                earliest, selected = date, label
    return matches, earliest, selected, best


def immediate_down(pairs, matches, pinned):
    by_name = dict(pairs)
    cases = {}
    for label, date in matches:
        pads = by_name[label]
        index = date + 1 - 7149
        cases[f"down-{date + 1}-{label}"] = (date, pads[:index] + (carry.DOWN,) + pads[index + 1:])
    assert len(cases) <= 7
    rows, receipt = boundary_grid("boundary-down-001", 7_300, ((label, case[1]) for label, case in cases.items()), pinned)
    results = []
    for label, trace in rows.items():
        date = cases[label][0]
        assert carry.x16(trace[date]) == MOUTH - 1 and carry.camera(trace[date]) == CAMERA
        ram = trace[date + 1]
        x, y = carry.x16(ram) // PIXEL, ram[0xCE]
        side, foot = (x + 3) & ~15, (x + 12) & ~15
        tiles = [recovery.audit.tile(ram, column, (y + 32) & ~15) for column in (side, foot)]
        redirect = next((f for f in range(date + 1, END + 1) if trace[f][0x750:0x752] != bytes((47, 0))), None)
        results.append(dict(label=label, before=point(date, trace[date]), down=point(date + 1, ram),
                            mouth_tiles=tiles, first_other_destination=redirect, end=point(END, trace[END])))
    del receipt["candidates"]
    return dict(receipt=receipt, results=results)


def boundary(pinned):
    original = original_buttons()
    singles = boundary_schedules(original)
    original_rows, first = boundary_grid("boundary-001", 8_500, singles, pinned)
    matches, earliest, selected, best = closest_boundary(original_rows)
    pairs = nearby_pairs(original, singles)
    paired_rows, second = boundary_grid("boundary-pair-001", 9_000, pairs, pinned)
    pair_matches, date, paired, pair_best = closest_boundary(paired_rows)
    evidence = None
    if selected or paired:
        use_pair = bool(paired and (earliest is None or date < earliest))
        case, date = (paired, date) if use_pair else (selected, earliest)
        trace = (paired_rows if use_pair else original_rows)[case]
        proof = pin_boundary(case, trace, second if use_pair else first)
        evidence = dict(label=case, last_safe=point(date, trace[date]),
                        down=point(7158, trace[7158]), end=point(END, trace[END]), proof=proof)
    del first["candidates"], second["candidates"]
    return dict(last_safe_matches=len(matches), paired_matches=len(pair_matches), best_single=best,
                best_pair=pair_best, selected=evidence, receipt=first, paired_receipt=second,
                immediate_down=immediate_down(pairs, pair_matches, pinned) if pair_matches else None)


def run(model_only):
    pinned, unbraked, sha = controls()
    result = dict(pinned_trace_sha256=sha, pinned_movie_sha256=carry.digest(MOVIE),
                  root=point(BRANCH, pinned[BRANCH]), model=model(pinned, unbraked))
    if model_only:
        return result
    cases = schedules()
    job = carry.job_for(MOVIE, BRANCH, END, cases, ((BRANCH, END),))
    assert job["limits"]["max_emulated_frames"] <= 25_000
    rows, receipt = carry.batch("source-contact-001", MOVIE, job, True)
    assert rows.pop("baseline") == {f: pinned[f] for f in range(BRANCH, END + 1)}
    inherited = rows["jump-7100-18-brake-0"]
    assert inherited == {f: unbraked[f] for f in inherited}
    del receipt["candidates"]
    return result | {"native": inspect(cases, rows), "receipt": receipt, "boundary": boundary(pinned)}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    modes = parser.add_mutually_exclusive_group()
    modes.add_argument("--model-only", action="store_true", help="skip the controller replay")
    modes.add_argument("--boundary-only", action="store_true", help="only replay the boundary controls")
    args = parser.parse_args()
    report = boundary(controls()[0]) if args.boundary_only else run(args.model_only)
    print(json.dumps(report, indent=2))
