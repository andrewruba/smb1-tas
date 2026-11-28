#!/usr/bin/env python3
"""Screen ordinary controller steering from a later World 8-4 wall support."""

import argparse
from itertools import groupby
import json
from pathlib import Path
import subprocess
import sys


ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "experiments/E155-eight-four-wall-contact-model"),
                str(ROOT / "experiments/E102-eight-four-delayed-wall-landing"),
                str(ROOT / "scripts")]
import screen as wall
import support as prior
from landing import TRACE_SHA256, MILESTONES_SHA256
from try_inputs_v2 import h, validate_config


OUT = ROOT / "local/experiments/E244"
ARCHIVE = prior.OUT / "support-checked-001"
DELAYED = OUT / "fceux-delayed-control-001"
START, FIRST_DOWN, END, FISH_END = 16164, 16180, 16183, 16365
MOUTH, RIGHT_EDGE, CUT = 2436 * 16, 2445 * 16 - 1, 2433 * 16 + 13
HOLD = range(1, 7)
GROUND = (0, 1, 2, 3, 64, 65, 66, 67)
DOWN = (4, 12, 68, 76)
AIR_DOWN = tuple(base | steer for base in DOWN for steer in range(4))
MAX_LAYER, MAX_ADVANCES = 350_000, 4_000_000


def observations():
    path, milestones = ARCHIVE / "trace.csv", ARCHIVE / "milestones.csv"
    assert prior.digest(path) == TRACE_SHA256 and prior.digest(milestones) == MILESTONES_SHA256
    record = json.loads((ARCHIVE / "run.json").read_text())
    assert record["status"] == "complete"
    assert record["outputs_sha256"][path.name] == TRACE_SHA256
    before = {row["episode_id"]: int(row["ram_hex"][2 * 0x1D:2 * 0x1D + 2], 16)
              for row in wall.rows(path) if int(row["frame"]) == START - 1}
    selected = {}
    for row in wall.rows(milestones):
        name = row["episode_id"]
        if row["milestone_id"] != "late_running_support" or not before[name]:
            continue
        ram = bytes.fromhex(row["ram_hex"])
        pose = wall.observed(ram)
        assert (int(row["frame"]), pose.y, pose.state) == (START, 96, 0)
        assert not pose.previous_a and pose.motion[2] >= 25
        key = pose.x, pose.motion, pose.sides
        selected.setdefault(key, (pose, name))
    assert len(selected) == 24 and prior.digest(prior.MOVIE) == prior.MOVIE_SHA256
    return list(selected.values()), record


def checked_model():
    checked = wall.validate()
    assert sum(checked.values()) == 80
    path = DELAYED / "trace.csv"
    report = json.loads((DELAYED / "validation.json").read_text())
    assert report["status"] == "complete" and report["trace_sha256"] == prior.digest(path)
    movie = ROOT / "experiments/E102-eight-four-delayed-wall-landing/candidates/delayed-airborne-landing.fm2"
    runtime = json.loads((ROOT / "toolchain.json").read_text())
    assert report["hashes"]["movie"] == prior.digest(movie)
    assert report["hashes"]["rom"] == runtime["baseline"]["rom_file_sha256"]
    assert report["hashes"]["emulator"] == runtime["fceux"]["binary_sha256"]
    exact = {int(row["frame"]): bytes.fromhex(row["ram_hex"]) for row in wall.rows(path)
             if START <= int(row["frame"]) <= END}
    for frame in range(START + 1, END + 1):
        after = exact[frame]
        assert after[0x0E] == 8
        assert wall.step(wall.observed(exact[frame - 1]), after[0x6FC]) == wall.observed(after), frame
    assert wall.observed(exact[END]).x == CUT
    return dict(existing_updates=checked, delayed_updates=END - START, delayed_trace=prior.digest(path))


def button(raw):
    return "".join(key if raw & (1 << index) else "." for index, key in enumerate("RLDUTSBA"))


def snapshot(state, frame, pre_state, path):
    name, controls = path
    return dict(seed=name, frame=frame, x=state.x / 16, y=state.y, speed=state.motion[0],
                force=state.motion[1], airborne=pre_state != 0, pads=list(map(button, controls)),
                enters=MOUTH <= state.x <= RIGHT_EDGE)


def screen(roots, label):
    layer = {(pose, START + hold): (name, b"") for pose, name in roots for hold in HOLD}
    advances, peak, best = 0, len(layer), {}
    last_frame = START
    for frame in range(START + 1, END + 1):
        following = {}
        for (pose, hold_through), (name, pads) in layer.items():
            if frame >= FIRST_DOWN and pose.x + wall.forward_bound(pose.motion[0], 1) >= CUT:
                for raw in AIR_DOWN if pose.state else DOWN:
                    after = wall.step(pose, raw)
                    advances += 1
                    if after.state or after.y != 64 or after.x < CUT:
                        continue
                    key = frame, after.x, after.motion, pose.state != 0
                    best.setdefault(key, (after, pose.state, (name, pads + bytes((raw,)))))
            if frame == END:
                continue
            for raw in range(4) if pose.state else GROUND:
                pad = raw | (128 if frame <= hold_through else 0)
                after = wall.step(pose, pad)
                advances += 1
                if not 0 <= after.y <= 96 or after.x + wall.forward_bound(after.motion[0], END - frame) < CUT:
                    continue
                following.setdefault((after, hold_through if frame < hold_through else 0),
                                     (name, pads + bytes((pad,))))
            if advances >= MAX_ADVANCES or len(following) > MAX_LAYER:
                break
        if advances >= MAX_ADVANCES or len(following) > MAX_LAYER:
            break
        layer = following
        peak, last_frame = max(peak, len(layer)), frame

    poses = [snapshot(state, frame, pre_state, path)
             for (frame, _, _, _), (state, pre_state, path) in best.items()]
    ordered = sorted(poses, key=lambda row: (
        not row["enters"], row["frame"] if row["enters"] else END, -row["x"], row["seed"]))
    leaders = {}
    for row in ordered:
        key = row["frame"], row["x"], row["speed"], row["airborne"]
        leaders.setdefault(key, row)
        if len(leaders) == 4:
            break
    return dict(label=label, starts=len(roots), advances=advances, peak=peak,
                last_checked_frame=last_frame, complete=last_frame == END,
                qualifying=sum(row["enters"] for row in poses), leaders=list(leaders.values()))


def model_result(measured, checks):
    actual = screen(measured, "measured")
    first, last = 2419 * 16, 2420 * 16 + 7
    groups = []
    for left in range(first, last + 1, 5):
        right = min(left + 4, last)
        roots = [item for item in wall.phase_starts(measured[0][0], range(left, right + 1))]
        hypothetical = [(pose, label) for pose, (_, label) in roots]
        group = screen(hypothetical, f"{left / 16}–{right / 16}")
        groups.append(group)
    return dict(checks=checks, observed=actual, hypothetical=groups,
                archive_trace=TRACE_SHA256, archive_supports=MILESTONES_SHA256)


def replay_config(leaders, archive):
    _, lines, indexes, _ = h.read_movie(prior.MOVIE)
    trials = []
    for index, leader in enumerate(leaders, 1):
        movie = ARCHIVE / "candidates" / f"{leader['seed']}.fm2"
        assert prior.digest(movie) == archive["candidate_sha256"][movie.name]
        _, seed_lines, seed_indexes, _ = h.read_movie(movie)
        assert lines[:indexes[prior.BRANCH]] == seed_lines[:seed_indexes[prior.BRANCH]]
        pads = {}
        for frame in range(prior.BRANCH + 1, START + 1):
            original = lines[indexes[frame - 1]].split(b"|")
            other = seed_lines[seed_indexes[frame - 1]].split(b"|")
            assert original[1] == other[1] and original[3:] == other[3:]
            pads[frame] = other[2].decode()
        pads.update(enumerate(leader["pads"], START + 1))
        assert max(pads) == leader["frame"]
        pads.update(dict.fromkeys(range(leader["frame"] + 1, 16186), button(4)))
        edits = []
        for mask, group in groupby(pads, key=pads.__getitem__):
            frames = list(group)
            edits.append(dict(frame=frames[0], length=len(frames), buttons=mask))
        trials.append(dict(id=f"leader-{index}", edits=edits))
    conditions = (
        ("pipe", FIRST_DOWN, 16190, {"0x000e": 3, "0x006d": 9, "0x00ce": 64,
                                     "0x0086": {"min": 132, "max": 140}}, "diagnostic"),
        ("fish", 16350, FISH_END, {"0x000e": 8, "0x006d": 12}, "section"),
    )
    milestones = [dict(id=name, kind=kind, start_frame=first, end_frame=last,
                        when={**prior.PLAY, "0x0750": 101, "0x0751": 12, **extra})
                  for name, first, last, extra, kind in conditions]
    return dict(schema_version=2, branch_frame=prior.BRANCH, end_frame=FISH_END,
                trials=trials, milestones=milestones, references={}, continuations=[],
                trace_windows=[dict(start_frame=START, end_frame=16185)],
                limits=dict(max_episodes=len(trials) + 1,
                            max_emulated_frames=prior.BRANCH + (len(trials) + 2) * (FISH_END - prior.BRANCH)))


def confirmed(result):
    selected = Path(__file__).with_name("candidates") / "late-steering.fm2"
    native = OUT / "native-001"
    native_report = json.loads((native / "run.json").read_text())
    assert native_report["status"] == "complete" and native_report["counters"]["control_replays"] == 1
    assert prior.digest(selected) == native_report["candidate_sha256"]["leader-1.fm2"]
    pinned = OUT / "fceux-leading-001"
    replay = json.loads((pinned / "validation.json").read_text())
    trace = pinned / "trace.csv"
    runtime = json.loads((ROOT / "toolchain.json").read_text())
    assert replay["status"] == "complete" and replay["trace_sha256"] == prior.digest(trace)
    assert replay["hashes"]["movie"] == prior.digest(selected)
    assert replay["hashes"]["rom"] == runtime["baseline"]["rom_file_sha256"]
    assert replay["hashes"]["emulator"] == runtime["fceux"]["binary_sha256"]
    frames = {int(row["frame"]): row["ram_hex"] for row in wall.rows(trace)}
    assert list(frames) == list(range(START, FISH_END + 1))
    matches = {}
    for file in ("trace.csv", "milestones.csv"):
        path = native / file
        assert prior.digest(path) == native_report["outputs_sha256"][file]
        matches[file] = [int(row["frame"]) for row in wall.rows(path) if row["episode_id"] == "leader-1"
                         and frames[int(row["frame"])] == row["ram_hex"]]
    assert matches["trace.csv"] == list(range(START, 16186))
    assert matches["milestones.csv"] == [16185, 16355]
    at_deadline = bytes.fromhex(frames[END])
    assert at_deadline[0x0B] & 4
    assert wall.observed(at_deadline).x / 16 == result["observed"]["leaders"][0]["x"]
    return dict(movie_sha256=prior.digest(selected), pinned_trace_sha256=prior.digest(trace),
                native_fceux_match_frames=matches["trace.csv"],
                pipe=matches["milestones.csv"][0], fish=matches["milestones.csv"][1])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("check", "screen", "replay", "report"))
    action = parser.parse_args().action
    measured, archive = observations()
    checks = checked_model()
    if action == "check":
        print(f"Checked {len(measured)} exact late roots and {checks['delayed_updates']} delayed replay updates.")
        return
    OUT.mkdir(parents=True, exist_ok=True)
    path = OUT / "model.json"
    if action == "screen":
        result = model_result(measured, checks)
        with path.open("x") as stream:
            json.dump(result, stream, indent=2)
            stream.write("\n")
        for arm in (result["observed"], *result["hypothetical"]):
            print(arm["label"], arm["advances"], arm["complete"], arm["qualifying"], arm["leaders"][:1])
        return
    result = json.loads(path.read_text())
    assert result["checks"] == checks
    if action == "report":
        print(json.dumps(dict(**result, verified=confirmed(result)), indent=2))
        return
    leaders = result["observed"]["leaders"]
    if not leaders:
        print("The measured screen found no path to the E102 comparison threshold.")
        return
    job = replay_config(leaders, archive)
    validate_config(job, h.read_movie(prior.MOVIE)[3])
    config = OUT / "native.json"
    with config.open("x") as stream:
        json.dump(job, stream, indent=2)
        stream.write("\n")
    subprocess.run([sys.executable, "scripts/try_inputs_v2.py", "--movie", str(prior.MOVIE),
                    "--config", str(config), "--out", str(OUT / "native-001")],
                   cwd=ROOT, check=True)


if __name__ == "__main__":
    main()
