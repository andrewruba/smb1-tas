#!/usr/bin/env python3
"""Compare the grounded Right+Down restart in stock World 4-2."""

import argparse
from collections import defaultdict
from itertools import product
import json
from pathlib import Path
import subprocess
import sys


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
OUT = ROOT / "local/experiments/E312"
sys.path.insert(0, str(ROOT / "experiments/E297-four-two-grounded-camera-refresh"))
import refresh


PARENT, FIRST, END = refresh.PARENT, refresh.FIRST, refresh.END
previous, bound = refresh.previous, refresh.bound
load, digest = refresh.load, refresh.digest
PULSE_FRAMES = range(6797, 6801)
PREPARATIONS = {"n": 0, "b": 64, "rb": 65, "lrb": 67}
PULSES = {"neutral": 0, "b-only": 64, "reset-left": 66, "down": 5, "down-b": 69}
CONTROLS = tuple(PULSES)[:3]
TARGET_X, TARGET_OFFSET = 9026, 132
MAX_TOTAL = 80_000


def pad_string(mask):
    return "".join(button if mask & (1 << bit) else "." for bit, button in enumerate("RLDUTSBA"))


def write_json(path, document):
    path.write_text(json.dumps(document, indent=2) + "\n")


def config(schedules, last, windows):
    trials = [dict(id=label, edits=previous.edits({frame: pad_string(pad) for frame, pad in pads.items()}))
              for label, pads in schedules.items()]
    advances = FIRST + (len(trials) + 2) * (last - FIRST)
    return dict(schema_version=2, branch_frame=FIRST, end_frame=last, trials=trials,
                milestones=[dict(id="endpoint", kind="diagnostic", start_frame=last, end_frame=last,
                                 when={"0x000e": 8})], references={}, continuations=[],
                trace_windows=[dict(start_frame=first, end_frame=last) for first, last in windows],
                limits=dict(max_episodes=len(trials) + 1, max_emulated_frames=advances))


def native(batch, job, archive, play):
    config_path, folder = OUT / f"{batch}.json", OUT / batch
    if play:
        OUT.mkdir(parents=True, exist_ok=True)
        write_json(config_path, job)
        subprocess.run([sys.executable, "-B", "scripts/try_inputs_v2.py", "--movie", str(PARENT),
                        "--config", str(config_path), "--out", str(folder)], cwd=ROOT, check=True,
                       stdout=sys.stderr)
    assert load(config_path) == job
    receipt, trace = load(folder / "run.json"), folder / "trace.csv"
    assert receipt["status"] == "complete" and receipt["counters"]["control_replays"] == 1
    assert receipt["outputs_sha256"][trace.name] == digest(trace)
    samples = defaultdict(dict)
    for row in bound.rows(trace):
        samples[row["episode_id"]][int(row["frame"])] = bytes.fromhex(row["ram_hex"])
    expected = ["baseline", *(trial["id"] for trial in job["trials"])]
    assert list(samples) == expected
    controls = samples.pop("baseline")
    assert all(archive[frame] == ram for frame, ram in controls.items())
    assert all(rams[FIRST] == archive[FIRST] and list(rams) == list(controls) for rams in samples.values())
    return samples, receipt, len(controls)


def point(frame, ram):
    return {**previous.point(frame, ram), "running_flag": ram[0x703], "running_timer": ram[0x783]}


def movement_key(ram):
    fields = (0x1D, 0xCE, 0x9F, 0x433, 0x416, 0x709, 0x70A, 0x708, 0x785, 0x490)
    return bound.position(ram), bound.camera(ram), bound.movement(ram), tuple(ram[i] for i in fields)


def family_name(frame, prefix):
    return f"p{frame}-{prefix}"


def preparation(archive, play=False):
    families, schedules = {}, {}
    for pulse in PULSE_FRAMES:
        prefixes = {"n": 0} if pulse == FIRST + 1 else PREPARATIONS
        for name, pad in prefixes.items():
            family = family_name(pulse, name)
            before = dict.fromkeys(range(FIRST + 1, pulse), pad)
            families[family] = pulse, before
            for role, pulse_mask in PULSES.items():
                schedules[f"{family}-{role}"] = {**before, pulse: pulse_mask,
                                                  **dict.fromkeys(range(pulse + 1, 6801), 65)}

    assert len(schedules) == 65
    job = config(schedules, 6800, [(FIRST, 6800)])
    assert job["limits"]["max_emulated_frames"] <= 7200
    traces, receipt, control_updates = native("preparations-001", job, archive, play)
    chosen = {}
    novel_states = set()
    for family, (pulse, _) in families.items():
        rams = {role: traces[f"{family}-{role}"][pulse] for role in PULSES}
        initial = next(iter(rams))
        previous_frame = traces[f"{family}-{initial}"][pulse - 1]
        if (previous_frame[0x0E], previous_frame[0x1D], previous_frame[0xCE]) != (8, 0, 128):
            continue
        down, down_b = (rams[role] for role in ("down", "down-b"))
        assert movement_key(down) == movement_key(down_b)
        if any(movement_key(down) == movement_key(rams[role]) for role in CONTROLS):
            continue
        pose = point(pulse, down)
        if (pose["state"], pose["y"], pose["engine"], pose["camera"]) != (0, 128, 8, 361):
            continue
        novel_states.add((pulse, movement_key(down)))
        rank = pose["x"], pose["side_timer"], pose["speed"]
        previous_choice = chosen.get(pulse)
        if previous_choice is None or rank > previous_choice[0]:
            chosen[pulse] = rank, family

    initial = {role: point(6797, traces[f"p6797-n-{role}"][6797]) for role in PULSES}
    down = initial["down"]
    assert (down["x"], down["camera"], down["speed"], down["force"], down["facing"],
            down["moving"], down["running_flag"], down["side_timer"]) == (479.4375, 361, 0, 24, 2, 1, 0, 16)
    assert (initial["neutral"]["force"], initial["neutral"]["running_flag"]) == (24, 40)
    assert (initial["b-only"]["force"], initial["b-only"]["moving"]) == (0, 2)
    assert chosen[FIRST + 1][1] == "p6797-n"

    selected = [family for _, family in chosen.values()]
    return families, traces, selected, {
        "trials": len(schedules), "pinned_control_samples": control_updates,
        "native_trace_sha256": receipt["outputs_sha256"]["trace.csv"],
        "distinct_filtered_states": len(novel_states), "selected_families": selected,
        "first_pulse": initial, "maximum_advances": job["limits"]["max_emulated_frames"],
    }


def schedules_for(families, selected):
    unique, provenance = {}, {}
    for family in selected:
        pulse, before = families[family]
        for role, (delay, wait), direction, hold, restart in product(
                ("down", *CONTROLS), ((1, 0), (2, 0), (2, 64)), range(4), range(1, 4), (64, 65)):
            launch = pulse + delay
            pads = {**before, pulse: PULSES[role]}
            if delay == 2:
                pads[pulse + 1] = wait
            pads.update(dict.fromkeys(range(launch, END + 1), 65))
            for frame in range(launch, launch + hold):
                pads[frame] |= 128
            pads[launch] = 192 | direction
            pads[launch + 1] = restart | (128 if hold > 1 else 0)
            key = tuple(sorted(pads.items()))
            if key in unique:
                continue
            label = (f"{family}-{role}-d{delay}-w{wait}-m{direction}"
                     f"-a{hold}-next{restart}")
            unique[key] = label
            provenance[label] = family, pulse, role
    schedules = {label: dict(pads) for pads, label in unique.items()}
    assert len(schedules) <= 1152
    return schedules, provenance


def candidate_point(name, role, pulse, rams, movie):
    observed = next((frame for frame, ram in rams.items() if frame > pulse and frame < END and
                     tuple(ram[i] for i in (0x0E, 0x1D, 0xCE, 0x490, 0x704)) == (8, 0, 112, 255, 0)), None)
    scrolls = next((frame for frame, ram in rams.items() if bound.camera(ram) > 361), None)
    end = point(END, rams[END])
    if end["engine"] != 8:
        return None
    return {"trial": name, "role": role, "movie": str(movie.relative_to(ROOT)),
            "last_held": None if scrolls is None else scrolls - 1,
            "prepare": point(pulse, rams[pulse]),
            "shelf": point(observed, rams[observed]) if observed is not None else None, "end": end}


def recover(archive, prep, play=False):
    families, starts, selected, prep_report = prep
    schedules, provenance = schedules_for(families, selected)
    available = tuple(schedules)
    stats, outcomes = [], []
    budget = prep_report["maximum_advances"]
    for index in range(0, len(available), 576):
        batch = f"launch-{index // 576 + 1:03}"
        subset = {name: schedules[name] for name in available[index:index + 576]}
        job = config(subset, END, [(FIRST, 6824), (END, END)])
        budget += job["limits"]["max_emulated_frames"]
        assert budget <= MAX_TOTAL
        frames_by_trial, report, checks = native(batch, job, archive, play)
        stats.append({"batch": batch, "trials": len(subset), "pinned_control_samples": checks,
                      "native_trace_sha256": report["outputs_sha256"]["trace.csv"]})
        for label, rams in frames_by_trial.items():
            family, pulse, role = provenance[label]
            saved = starts[f"{family}-{role}"]
            assert all(rams[frame] == saved[frame] for frame in range(FIRST, pulse + 1))
            movie = OUT / batch / "candidates" / f"{label}.fm2"
            row = candidate_point(label, role, pulse, rams, movie)
            if row is not None:
                outcomes.append(row)
    assert budget <= MAX_TOTAL

    def pace(row):
        end = row["end"]
        return end["x"], end["separation"], end["speed"]

    down = [row for row in outcomes if row["role"] == "down"]
    ordinary = [row for row in outcomes if row["role"] != "down"]
    joint = [row for row in down if row["end"]["x"] * 16 >= TARGET_X
             and row["end"]["speed"] == 40 and row["end"]["separation"] >= TARGET_OFFSET]
    best_down = max(down, key=pace)
    held = max((row for row in down if row["end"]["separation"] >= TARGET_OFFSET), key=pace, default=None)
    strongest = max(joint, key=pace) if joint else held or best_down
    picks = [strongest["trial"]]
    if not joint and best_down["trial"] != strongest["trial"]:
        picks.append(best_down["trial"])
    chosen = [next(row for row in down if row["trial"] == name) for name in picks]
    return {"launch_batches": stats, "native_advances_ceiling": budget,
            "launch_trials": len(available), "live_down_outcomes": len(down),
            "qualifying_down_outcomes": len(joint), "best_down": best_down, "best_held_down": held,
            "best_ordinary": max(ordinary, key=pace, default=None), "selected": chosen}


def compare_pin(path, expected):
    folder = path.parent
    validation = load(folder / "validation.json")
    movie = ROOT / expected["movie"]
    assert validation["status"] == "complete" and validation["trace_sha256"] == digest(path)
    assert validation["hashes"]["movie"] == digest(movie)
    assert validation["hashes"]["rom"] == previous.TOOLCHAIN["baseline"]["rom_file_sha256"]
    assert validation["hashes"]["emulator"] == previous.TOOLCHAIN["fceux"]["binary_sha256"]
    frames = {int(row["frame"]): bytes.fromhex(row["ram_hex"]) for row in bound.rows(path)}
    trace = movie.parent.parent / "trace.csv"
    native_receipt = load(movie.parent.parent / "run.json")
    assert native_receipt["candidate_sha256"][movie.name] == digest(movie)
    native = {int(row["frame"]): bytes.fromhex(row["ram_hex"]) for row in bound.rows(trace)
              if row["episode_id"] == expected["trial"]}
    assert all(frames[frame] == ram for frame, ram in native.items())
    assert point(END, frames[END]) == expected["end"]
    return {"trial": expected["trial"], "matched_full_ram_samples": len(native),
            "movie_sha256": digest(movie), "trace_sha256": digest(path), "end": expected["end"]}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("prep", "launch", "report", "pins"))
    args = parser.parse_args()
    if args.stage == "pins":
        report = load(OUT / "report.json")
        selected = report["recovery"]["selected"]
        report["pinned"] = [compare_pin(OUT / f"pin-{i + 1}" / "trace.csv", item)
                            for i, item in enumerate(selected)]
        print(json.dumps(report, indent=2))
        return
    archive, _ = refresh.pinned()
    prep = preparation(archive, play=args.stage == "prep")
    report = {"preparations": prep[-1]}
    if args.stage == "prep":
        print(json.dumps(report, indent=2))
        return
    report["recovery"] = recover(archive, prep, play=args.stage == "launch")
    write_json(OUT / "report.json", report)
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
