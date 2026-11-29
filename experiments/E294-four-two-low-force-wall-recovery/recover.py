#!/usr/bin/env python3
"""Compare fractional acceleration during the low-force stock NES wall fall."""

import argparse
from collections import defaultdict
import json
from itertools import product
import os
from pathlib import Path
import subprocess
import sys


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
EXPERIMENTS = ROOT / "experiments"
OUT = ROOT / "local/experiments/E294"
PARENT = EXPERIMENTS / "E122-four-two-facing-clip-exit/candidates/phase3-approach.fm2"
ARCHIVE = ROOT / "local/experiments/E122/fceux-phase3-approach-001"
MOVIE_SHA = "342e374c143dfa8c57dd7c23220b49261f54c5f84de87c5a64f53d03964cd50c"
TRACE_SHA = "d7b58d06ce4f5b753724dd6da452ef8a26be917a27c0e9fa0d6b9e66eedadb10"
FIRST, FLOOR, END = 6790, 6796, 6843
B, RB = "......B.", "R.....B."
HORIZONTAL = ("..", ".L", "R.", "RL")
PULSE = "wall-01-held"
sys.path.insert(0, str(EXPERIMENTS / "E265-four-two-late-clip-steering"))
from steer import TOOLCHAIN, VERIFY, digest, pose

sys.path.insert(0, str(EXPERIMENTS / "E200-four-two-clip-jump-edge"))
import bound


def load(path):
    return json.loads(path.read_text())


def archive():
    receipt = load(ARCHIVE / "validation.json")
    trace = ARCHIVE / "trace.csv"
    assert receipt["status"] == "complete"
    assert receipt["hashes"]["movie"] == digest(PARENT) == MOVIE_SHA
    assert receipt["trace_sha256"] == digest(trace) == TRACE_SHA
    assert receipt["hashes"]["rom"] == TOOLCHAIN["baseline"]["rom_file_sha256"]
    assert receipt["hashes"]["emulator"] == TOOLCHAIN["fceux"]["binary_sha256"]
    data = {int(row["frame"]): bytes.fromhex(row["ram_hex"]) for row in bound.rows(trace)
            if FIRST <= int(row["frame"]) <= END}
    assert list(data) == list(range(FIRST, END + 1))
    start = pose(FIRST, data[FIRST])
    assert (start["x"], start["y"], start["camera"], start["speed"], start["force"],
            start["side_timer"], start["collision"], start["facing"], start["moving"]) == (
                473.375, 118, 361, 0, 24, 16, 253, 2, 2)
    assert (data[FIRST][0x700], data[FIRST][0x703]) == (1, 40)
    return data


def edits(pads):
    return [dict(frame=frame, length=1, buttons=pad) for frame, pad in sorted(pads.items())]


def config(first, trials, windows, cap):
    ceiling = first + (len(trials) + 2) * (END - first)
    assert ceiling <= cap
    progress = dict(id="shelf-pace", kind="diagnostic", start_frame=END, end_frame=END,
                    when={"0x000e": 8, "0x006d": 2})
    return dict(schema_version=2, branch_frame=first, end_frame=END, trials=trials,
                milestones=[progress], references={}, continuations=[],
                trace_windows=[dict(start_frame=lo, end_frame=hi) for lo, hi in windows],
                limits=dict(max_episodes=len(trials) + 1,
                            max_emulated_frames=ceiling))


def phase_job():
    trials = []
    for mask in range(64):
        pulses = {FIRST + bit + 1: RB for bit in range(6) if mask & (1 << bit)}
        trials.append(dict(id=f"wall-{mask:02x}-held", edits=edits(pulses)))
        if not mask & 1:
            trials.append(dict(id=f"wall-{mask:02x}-released", edits=edits({6791: B, **pulses})))
    assert len(trials) == 96
    return config(FIRST, trials, [(FIRST, END)], 12_000)


def carry_job():
    trials = []
    for launch, hold, (direction, next_direction) in product(
            (6797, 6798, 6799), (1, 2, 3, 5), product(HORIZONTAL, repeat=2)):
        preparation = ("........",) if launch == 6797 else ("........", RB, "RL....B.")
        for index, pre in enumerate(preparation):
            pads = dict.fromkeys(range(FLOOR + 1, launch), pre)
            pads.update(dict.fromkeys(range(launch, 6812), RB))
            for frame in range(launch, launch + hold):
                pads[frame] = RB[:-1] + "A"
            for frame, horizontal in ((launch, direction), (launch + 1, next_direction)):
                pads[frame] = horizontal + pads[frame][2:]
            directions = "".join(str(HORIZONTAL.index(mask)) for mask in (direction, next_direction))
            trials.append(dict(id=f"j{launch}-{hold}-p{index}-{directions}", edits=edits(pads)))
    assert len(trials) == 448
    return config(FLOOR, trials, [(FLOOR, 6819), (END, END)], 28_000)


def run(name, movie, job, check=False):
    OUT.mkdir(parents=True, exist_ok=True)
    path = OUT / f"{name}.json"
    path.write_text(json.dumps(job, indent=2) + "\n")
    arguments = ["--check"] if check else ["--out", str(OUT / name)]
    subprocess.run([sys.executable, "-B", "scripts/try_inputs_v2.py", "--movie", str(movie),
                    "--config", str(path), *arguments], cwd=ROOT, check=True)


def native(name, movie, job):
    directory = OUT / name
    receipt = load(directory / "run.json")
    trace = directory / "trace.csv"
    assert receipt["status"] == "complete" and receipt["config"] == job
    assert receipt["hashes_sha256"]["movie"] == digest(movie)
    assert receipt["outputs_sha256"][trace.name] == digest(trace)
    assert receipt["counters"]["control_replays"] == 1
    samples = defaultdict(dict)
    for row in bound.rows(trace):
        samples[row["episode_id"]][int(row["frame"])] = bytes.fromhex(row["ram_hex"])
    wanted = ["baseline", *(row["id"] for row in job["trials"])]
    assert list(samples) == wanted
    frames = [frame for window in job["trace_windows"]
              for frame in range(window["start_frame"], window["end_frame"] + 1)]
    assert all(list(rows) == frames and all(len(ram) == 2048 for ram in rows.values())
               for rows in samples.values())
    first = job["branch_frame"]
    assert all(rows[first] == samples["baseline"][first] for rows in samples.values())
    return samples, receipt


def point(frame, ram):
    return dict(**pose(frame, ram), cache=ram[0x700], y_fraction=ram[0x416])


def movie_path(receipt, batch, name):
    movie = OUT / batch / "candidates" / (name + ".fm2")
    assert receipt["candidate_sha256"][movie.name] == digest(movie)
    return movie


def floor_key(ram):
    fields = (0x1D, 0xCE, 0x9F, 0x433, 0x416, 0x709, 0x70A, 0x708, 0x0D, 0x785, 0x490)
    return bound.position(ram), bound.camera(ram), bound.movement(ram), tuple(ram[i] for i in fields)


def phases():
    archive_poses = archive()
    traces, receipt = native("phase", PARENT, phase_job())
    assert traces["baseline"] == archive_poses == traces["wall-00-held"]
    pulse = point(FIRST + 1, traces[PULSE][FIRST + 1])
    original = point(FIRST + 1, archive_poses[FIRST + 1])
    assert (pulse["force"], pulse["x"], pulse["side_timer"], pulse["speed"]) == (232, 474.375, 16, 0)
    assert (pulse["x"], pulse["camera"], pulse["side_timer"]) == (
        original["x"], original["camera"], original["side_timer"])
    floors = {}
    for name, rows in traces.items():
        ram = rows[FLOOR]
        state = point(FLOOR, ram)
        if ((state["engine"], state["state"], state["y"]) == (8, 0, 128)
                and state["x"] >= 478 and state["camera"] in (361, 362) and state["speed"] >= 0):
            floors.setdefault(floor_key(ram), (name, state))
    floors.pop(floor_key(archive_poses[FLOOR]))
    candidates = sorted(floors.values(), key=lambda item: (-item[1]["x"], -item[1]["speed"],
                                                         -item[1]["force"], item[0]))
    zero = [item for item in candidates if item[1]["speed"] == 0]
    positive = [item for item in candidates if item[1]["speed"] > 0]
    selected = [dict(trial=name, floor=state) for name, state in zero[:2] + positive[:2]]
    return traces, receipt, dict(control_trace_sha256=TRACE_SHA, sampled_schedules=96,
                           trace_sha256=receipt["outputs_sha256"]["trace.csv"],
                           pulse=pulse, stock_step=original, distinct_changed_floors=len(floors),
                           distinct_positive_floors=len(positive), selected=selected)


def carry():
    traces, receipt, summary = phases()
    job = carry_job()
    assert len(summary["selected"]) * job["limits"]["max_emulated_frames"] <= 112_000
    for root in summary["selected"]:
        name = root["trial"]
        run(f"carry-{name}", movie_path(receipt, "phase", name), job)


def collect(traces, receipt, summary):
    candidates = {}
    supports = {}
    counters = {}
    for name, frames in traces.items():
        if name != "baseline":
            candidates["phase", name] = frames
    for root in summary["selected"]:
        name = root["trial"]
        batch = f"carry-{name}"
        movie = movie_path(receipt, "phase", name)
        data, run_receipt = native(batch, movie, carry_job())
        control = data.pop("baseline")
        assert all(ram == traces[name][frame] for frame, ram in control.items())
        for trial, frames in data.items():
            candidates[batch, trial] = frames
        counters[batch] = dict(trials=len(data), trace_sha256=run_receipt["outputs_sha256"]["trace.csv"])
    for key, frames in candidates.items():
        for frame, ram in frames.items():
            if not 6809 <= frame <= 6819:
                continue
            if tuple(ram[i] for i in (0x0E, 0x1D, 0xCE, 0x490, 0x704)) != (8, 0, 112, 255, 0):
                continue
            x, state = bound.position(ram), bound.movement(ram)
            camera, timer = bound.camera(ram), ram[0x785]
            held_reach = x + bound.relaxed_motion(state[0], max(0, timer - 1))
            ceiling = x + bound.relaxed_motion(state[0], END - frame)
            if held_reach // 16 - camera >= 132:
                supports.setdefault((frame, x, camera, state, timer), (key, ceiling))
    projection, total = [], 0
    for (frame, x, camera, state, timer), (key, ceiling) in supports.items():
        if ceiling >= bound.TARGET:
            result, count = bound.search(frame, x, state, 2_000_000 - total)
            total += count
            projection.append(dict(trial=list(key), frame=frame, x=x / 16, camera=camera, speed=state[0],
                                   force=state[1], timer=timer, possible_x=result / 16))
    live = [(key, point(END, frames[END])) for key, frames in candidates.items() if frames[END][0x0E] == 8]
    retained = [item for item in live if item[1]["separation"] >= 132 and item[1]["speed"] == 40]
    order = lambda item: (-item[1]["x"], -item[1]["separation"], item[0])
    stock_floor = floor_key(traces["baseline"][FLOOR])
    distinct = [item for item in retained if floor_key(candidates[item[0]][FLOOR]) != stock_floor]
    assert distinct
    best = min(distinct, key=order)
    fastest = min((item for item in live if item[1]["speed"] == 40), key=order)
    result = dict(batches=counters, live=len(live), comparable_running=len(retained),
                  best_changed=dict(trial=list(best[0]), end=best[1]),
                  best_held_end_matches_stock=candidates[best[0]][END] == traces["baseline"][END],
                  fastest=dict(trial=list(fastest[0]), end=fastest[1]),
                  leading_running=[dict(trial=list(key), end=state) for key, state in sorted(retained, key=order)[:4]],
                  open_supports=len(supports), ordinary_model_advances=total, projection=projection)
    return fastest[0], candidates, result


def verify(key, expected, keep, play=False):
    batch, trial = key
    receipt = load(OUT / batch / "run.json")
    movie = movie_path(receipt, batch, trial)
    folder = OUT / f"direct-{keep}"
    if play and not (folder / "validation.json").is_file():
        subprocess.run([sys.executable, "-B", str(VERIFY), "--movie", str(movie), "--out", str(folder),
                        "--start", str(FIRST), "--end", str(END)], cwd=ROOT, check=True, stdout=sys.stderr,
                       env=dict(os.environ, QT_QPA_PLATFORM="offscreen", SDL_VIDEODRIVER="dummy"))
    report = load(folder / "validation.json")
    trace = folder / "trace.csv"
    assert report["status"] == "complete" and report["trace_sha256"] == digest(trace)
    assert report["hashes"]["movie"] == digest(movie)
    assert report["hashes"]["rom"] == TOOLCHAIN["baseline"]["rom_file_sha256"]
    assert report["hashes"]["emulator"] == TOOLCHAIN["fceux"]["binary_sha256"]
    samples = {int(row["frame"]): bytes.fromhex(row["ram_hex"]) for row in bound.rows(trace)}
    assert all(samples[frame] == ram for frame, ram in expected.items())
    witness = HERE / "candidates" / (keep + ".fm2")
    if play:
        witness.parent.mkdir(exist_ok=True)
        witness.write_bytes(movie.read_bytes())
    assert digest(witness) == report["hashes"]["movie"]
    return dict(trial=list(key), matched_samples=len(expected), movie_sha256=digest(witness),
                trace_sha256=digest(trace), floor=point(FLOOR, samples[FLOOR]), end=point(END, samples[END]))


def compare_early_shelf(candidates):
    folder = ROOT / "local/experiments/E200/phase3-6797-001"
    trace = folder / "trace.csv"
    receipt = load(folder / "run.json")
    assert receipt["status"] == "complete"
    trace_hash = digest(trace)
    assert trace_hash == receipt["outputs_sha256"][trace.name]
    name = "input-20-a1"
    older = {int(row["frame"]): bytes.fromhex(row["ram_hex"])
             for row in bound.rows(trace) if row["episode_id"] == name}
    new = candidates["carry-wall-01-held", "j6797-1-p0-00"]
    checked = list(range(6798, 6816))
    assert all(older[frame] == new[frame] for frame in checked)
    return dict(previous_trial=name, previous_trace_sha256=trace_hash,
                newer_trial="j6797-1-p0-00", first_frame=checked[0], last_frame=checked[-1],
                matching_full_ram_samples=len(checked))


def results(play):
    traces, receipt, phase = phases()
    best, candidates, carry = collect(traces, receipt, phase)
    prefix = {} if best[0] == "phase" else {
        frame: ram for frame, ram in traces[best[0].removeprefix("carry-")].items() if frame < FLOOR}
    witnesses = {
        "force-pulse": verify(("phase", PULSE), traces[PULSE], "force-pulse", play),
        "recovery": verify(best, prefix | candidates[best], "recovery", play),
    }
    return dict(phase=phase, carry=carry, early_shelf_overlap=compare_early_shelf(candidates), witnesses=witnesses)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("check", "phase", "carry", "analyze", "verify", "report"))
    args = parser.parse_args()
    if args.stage in ("check", "phase"):
        archive()
        if args.stage == "check":
            run("phase-check", PARENT, phase_job(), check=True)
            assert carry_job()["limits"]["max_emulated_frames"] * 4 <= 112_000
            print(f"{bound.verify_control()[1]} checked ordinary movement updates")
        else:
            run("phase", PARENT, phase_job())
    elif args.stage == "carry":
        carry()
    elif args.stage == "analyze":
        _, _, report = collect(*phases())
        print(json.dumps(report, indent=2))
    else:
        print(json.dumps(results(play=args.stage == "verify"), indent=2))


if __name__ == "__main__":
    main()
