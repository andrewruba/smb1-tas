#!/usr/bin/env python3
"""Compare ordinary controller braking on the last brick in NES 4-2."""

import argparse
from collections import Counter
import csv
import importlib.util
from itertools import product
import json
from pathlib import Path


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
ARCHIVE = ROOT / "local/experiments/E148"
OUT = ROOT / "local/experiments/E490"
BRANCH, END = 7119, 7160
PIXEL = 16
MOUTH = 1348 * PIXEL
EARLIEST_SECOND_SIDE = 1328 * PIXEL
LATEST_SECOND_X = 1336 * PIXEL
SEEDS = (
    ("left", "c00-f7112-n4-last7126"),
    ("left", "c04-f7112-n4-last7126"),
    ("left", "c12-f0-n0-last7126"),
    ("right", "c00-f7112-n4-last7126"),
    ("right", "c04-f0-n0-last7126"),
)
WEST_SEEDS = (
    ("left", "c12-f7110-n6-last7119"),
    ("left", "c04-f7110-n6-last7119"),
    ("left", "c04-f7111-n6-last7119"),
    ("left", "c04-f7112-n6-last7119"),
)
SELECTED_ROOT = "left-c04-f7110-n6-last7119"
SELECTED_MOVIE = HERE / "candidates/earliest-turn.fm2"

spec = importlib.util.spec_from_file_location(
    "carry", HERE.parent / "E320-four-two-fast-release-source/carry.py"
)
carry = importlib.util.module_from_spec(spec)
spec.loader.exec_module(carry)
carry.OUT = OUT


def campaign(side):
    archived = ARCHIVE / f"{side}-001"
    run = carry.load(archived / "run.json")
    trace = archived / "trace.csv"
    assert run["status"] == "complete"
    assert carry.digest(trace) == run["outputs_sha256"][trace.name]
    ids = {name for face, name in (*SEEDS, *WEST_SEEDS) if face == side}
    rows = {name: {} for name in ids}
    with trace.open(newline="") as stream:
        for row in csv.DictReader(stream):
            name = row["episode_id"]
            if name in rows:
                rows[name][int(row["frame"])] = bytes.fromhex(row["ram_hex"])
    return archived, run, rows


def trial_inputs(movie, branch):
    native = tuple(row.split("|")[2] for row in movie.read_text().splitlines() if row.startswith("|"))
    assert len(native) >= END
    cases = []
    initial = product(range(7120, 7129), (1, 2), (2, 4, 6, 8, 10, 12, 14, 16, 20), (0,))
    west = product(range(7121, 7125), (0, 1, 2), (8, 12, 16, 20), (0, 1, 2, 4))
    params = initial if branch == BRANCH else west
    for first, clamped, brake, jump in params:
        before = native[branch:first - 1]
        after = (carry.RIGHT,) * (END + 1 - first - clamped - brake)
        name = f"f{first}-c{clamped}-b{brake}" + (f"-a{jump}" if jump else "")
        turn = (carry.BRAKE[:-1] + "A",) * jump + (carry.BRAKE,) * (brake - jump)
        cases.append((name, before + (carry.BOTH,) * clamped + turn + after))
    return cases


def safe(ram):
    return carry.live(ram) and carry.camera(ram) <= 1216 and ram[0x750:0x752] == bytes((47, 0))


def projected_move(updates):
    return sum(min(40, 2 * t) for t in range(1, updates + 1))


def optimistic_second(frame, x):
    possible = [min(x + projected_move(moves) + PIXEL, LATEST_SECOND_X) + projected_move(END - frame - moves)
                for moves in range(1, END - frame + 1)
                if x + projected_move(moves) >= EARLIEST_SECOND_SIDE]
    return max(possible, default=0)


def compare(samples):
    counts = Counter()
    first_clamp, first_west, first_return, furthest, lip = None, None, None, None, None
    branch = min(samples)
    previous = samples[branch]
    for frame, ram in samples.items():
        if frame != branch and safe(ram):
            x = carry.x16(ram)
            y = ram[0xCE]
            if previous[0x1D] == 0 and previous[0x57] == 40 and ram[0x57] == 24 and ram[0x33] == 3:
                first_clamp = first_clamp or carry.pose(frame, ram)
                counts["ground_clamp_rows"] += 1
            if 1300 * PIXEL <= x <= 1330 * PIXEL and 120 <= y <= 143 and ram[0x57] >= 128:
                first_west = first_west or carry.pose(frame, ram)
                counts["westward_side_band_rows"] += 1
            if (1309 * PIXEL <= x < 1311 * PIXEL and 112 <= y <= 143 and ram[0x785] == 16
                    and ram[0x57] == 0 and not ram[0x490] & 2 and previous[0x785] < 16):
                first_return = first_return or carry.pose(frame, ram)
                counts["east_face_reset_rows"] += 1
            if furthest is None or x > furthest["x"] * PIXEL:
                furthest = carry.pose(frame, ram)
            if x >= MOUTH and y == 128 and ram[0x1D] == 0:
                lip = lip or carry.pose(frame, ram)
                counts["source_support_rows"] += 1
        previous = ram
    return counts, dict(clamp=first_clamp, west=first_west, reset=first_return, furthest=furthest, lip=lip)


def best(poses, key, rank):
    eligible = [dict(movie=name, **item[key]) for name, item in poses.items() if item[key]]
    return min(eligible, key=rank, default=None)


def run(side, name, archived, ancestor, archived_rows):
    movie = archived / "candidates" / f"{name}.fm2"
    assert carry.digest(movie) == ancestor["candidate_sha256"][movie.name]
    branch = BRANCH if (side, name) in SEEDS else BRANCH + 1
    clips = ((branch, END),)
    job = carry.job_for(movie, branch, END, trial_inputs(movie, branch), clips)
    assert len(job["trials"]) <= (162 if branch == BRANCH else 192)
    assert job["limits"]["max_emulated_frames"] <= 15000
    data, receipt = carry.batch(f"{side}-{name}", movie, job, True)
    control = data.pop("baseline")
    assert all(control[f] == archived_rows[f] for f in range(branch, 7140))
    if branch != BRANCH:
        assert control[branch][0xCE] == 112 and control[branch][0x1D] == 0
    counts, poses = Counter(), {}
    for episode, samples in data.items():
        rows, poses[episode] = compare(samples)
        counts.update(rows)
    first = lambda point: (point["frame"], -point["x"], point["movie"])
    furthest = lambda point: (-point["x"], point["camera"], point["frame"], point["movie"])
    reset = best(poses, "reset", first)
    if reset:
        reset["favorable_second_hold_end_x"] = optimistic_second(reset["frame"], int(reset["x"] * PIXEL)) / PIXEL
    picks = dict(clamp=best(poses, "clamp", first), west=best(poses, "west", first), reset=reset,
                 furthest=best(poses, "furthest", furthest), lip=best(poses, "lip", first))
    for pick in picks.values():
        if pick:
            pick["movie_sha256"] = receipt["candidates"][f"{pick['movie']}.fm2"]
    receipt.pop("candidates")
    episodes = {kind: sum(pose[kind] is not None for pose in poses.values()) for kind in picks}
    return dict(source=movie.stem, source_sha256=carry.digest(movie), counts=dict(sorted(counts.items())),
                control_samples=7140-branch, branch=carry.pose(branch, control[branch]), picks=picks,
                episodes=episodes, receipt=receipt)


def validate_selected(selected):
    sha = carry.digest(SELECTED_MOVIE)
    assert sha == selected["movie_sha256"]
    fceux, trace_sha = carry.pin_samples(SELECTED_MOVIE, OUT / "fceux-earliest-turn-001")
    native = {f: ram for name, f, ram in carry.observed(OUT / SELECTED_ROOT) if name == selected["movie"]}
    assert fceux == native and list(fceux) == list(range(7120, END + 1))
    return dict(movie_sha256=sha, trace_sha256=trace_sha, matching_full_ram_samples=len(fceux),
                first_safe_westward_side_band_sample=selected)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--verify", action="store_true", help="Include the selected original-start FCEUX trace.")
    args = parser.parse_args()
    source = carry.load(ROOT / "toolchain.json")["game_disassembly"]
    checksum = carry.digest(ROOT / source["source_path"] / "src/prg.asm")
    assert checksum == source["verification"]["source_files_sha256"]["src/prg.asm"]
    archives = {side: campaign(side) for side in ("left", "right")}
    results = {}
    for side, name in (*SEEDS, *WEST_SEEDS):
        folder, receipt, rows = archives[side]
        results[f"{side}-{name}"] = run(side, name, folder, receipt, rows[name])
    best_brick_reset_x = 1311 * PIXEL - 1
    deadline = max(f for f in range(BRANCH + 1, END) if optimistic_second(f, best_brick_reset_x) >= MOUTH)
    report = dict(game_source_sha256=checksum, favorable_first_reset_deadline=deadline, results=results)
    if args.verify:
        report["original_start_fceux"] = validate_selected(results[SELECTED_ROOT]["picks"]["west"])
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
