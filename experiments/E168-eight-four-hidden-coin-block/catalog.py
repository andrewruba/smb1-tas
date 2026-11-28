#!/usr/bin/env python3
"""Verify the hidden-block controller batch and its pinned FCEUX replays."""

import argparse
from collections import Counter
import csv
import json
from pathlib import Path

from scout import DEADLINE, END, OUT, PARENT, ROOT, digest, verify_parent


HERE = Path(__file__).resolve().parent
SELECTED = {
    "foot": ("j16139-h8-right", "reveal-and-foot"),
    "pass": ("j16150-h6-right", "reveal-and-pass"),
}


def rows(path):
    with path.open(newline="") as stream:
        yield from csv.DictReader(stream)


def world_x(ram):
    return ram[0x6D] * 256 + ram[0x86] + ram[0x400] / 256


def pose(frame, ram):
    return dict(frame=frame, x=world_x(ram), y=ram[0xCE], speed=ram[0x57],
                vertical_speed=(ram[0x9F] + 128) % 256 - 128, state=ram[0x1D], engine=ram[0x0E],
                hidden_tile=ram[0x646], coin_tally=ram[0x748], side_timer=ram[0x785])


def native():
    folder = OUT / "scout-001"
    run_path = folder / "run.json"
    run = json.loads(run_path.read_text())
    assert run["status"] == "complete" and run["hashes_sha256"]["movie"] == digest(PARENT)
    assert run["counters"] == dict(episodes=541, control_replays=1, emulated_frames=47567, comparison_frames=58)
    for name in ("milestones.csv", "trace.csv"):
        assert digest(folder / name) == run["outputs_sha256"][name]
    events = list(rows(folder / "milestones.csv"))
    activations = {row["episode_id"]: int(row["frame"]) for row in events if row["milestone_id"] == "block"}
    assert len(activations) == 256 and min(activations.values()) == 16152
    assert [(r["episode_id"], int(r["frame"])) for r in events if r["milestone_id"] == "pipe-entry"] == [
        ("baseline", DEADLINE + 1),
    ]
    assert not any(r["milestone_id"] == "ground-112" for r in events)

    stopped = Counter()
    first_floor = {}
    wall_approach = []
    selected_frames = {episode: {} for episode, _ in SELECTED.values()}
    for row in rows(folder / "trace.csv"):
        episode, frame = row["episode_id"], int(row["frame"])
        if episode not in activations:
            continue
        ram = bytes.fromhex(row["ram_hex"])
        if episode in selected_frames:
            selected_frames[episode][frame] = ram
        if frame == activations[episode]:
            assert (ram[0x646], ram[0x748], ram[0x9F]) == (35, 1, 0)
            if ram[0x785] == 16:
                assert ram[0x57] == 0
                stopped[ram[0xCE]] += 1
        if frame > activations[episode] and ram[0x0E] == 8 and ram[0xB5] == 1 and ram[0x1D] == 0:
            first_floor.setdefault(episode, pose(frame, ram))
        if frame >= 16161 and world_x(ram) >= 2420 and ram[0x0E] == 8 and ram[0xB5] == 1:
            wall_approach.append((ram[0xCE], frame, -world_x(ram), episode))

    assert sum(stopped.values()) == 64 and sum(stopped[y] for y in (126, 127)) == 29
    assert len(first_floor) == len(activations) and all(state["y"] == 176 for state in first_floor.values())
    assert min(wall_approach) == (149, 16163, -2421.0625, SELECTED["pass"][0])
    first = min(first_floor.values(), key=lambda item: item["frame"])
    assert first["frame"] == 16164
    evidence = dict(run_sha256=digest(run_path), config_sha256=run["hashes_sha256"]["config"],
                    native_counters=run["counters"], activation_frames=dict(sorted(Counter(activations.values()).items())),
                    stopped_activation_heights=dict(sorted(stopped.items())),
                    earliest_ground_after_activation=first, minimum_y_at_raised_pipe_approach=149,
                    baseline_pipe=16184, changed_pipe_entries=0)
    return run, activations, selected_frames, first_floor, evidence


def verify_replay(replay, movie, hashes, native_frames, checkpoints):
    run_id = "001" if replay == "foot" else "002"
    folder = OUT / f"fceux-{replay}-{run_id}"
    source = ROOT / "toolchain.json"
    tools = json.loads(source.read_text())
    trace, hooks = folder / "trace.csv", folder / "hooks.csv"
    validation = json.loads((folder / "validation.json").read_text())
    assert validation["status"] == "complete" and validation["trace_sha256"] == digest(trace)
    assert validation["hashes"]["movie"] == digest(movie) == hashes
    assert validation["hashes"]["rom"] == tools["baseline"]["rom_file_sha256"]
    assert validation["hashes"]["emulator"] == tools["fceux"]["binary_sha256"]
    fceux = {int(row["frame"]): bytes.fromhex(row["ram_hex"]) for row in rows(trace)}
    assert sorted(fceux) == list(range(16150, END + 1))
    assert len(native_frames) == END - 16151 + 1 and all(fceux[f] == ram for f, ram in native_frames.items())
    assert all(frame in fceux for frame in checkpoints)
    evidence = dict(movie_sha256=hashes, trace_sha256=digest(trace), hooks_sha256=digest(hooks),
                    matching_ram_samples=len(native_frames), observations=[pose(f, fceux[f]) for f in sorted(set(checkpoints))])
    if replay == "foot":
        activation = next(frame for frame, ram in fceux.items() if ram[0x646] == 35)
        contacts = [row for row in rows(hooks) if int(row["frame"]) == activation]
        relevant = [row for row in contacts if row["site"] in ("foot_check", "impede")]
        assert [row["site"] for row in relevant] == ["foot_check", "impede"]
        foot, correction = relevant
        assert int(foot["s0"]) == int(foot["s3"]) == 35 and int(foot["s4"]) == 14
        assert [int(correction[k]) for k in ("s0", "x_page", "x", "x_sub", "y", "speed")] == [1, 9, 89, 144, 126, 40]
        assert world_x(fceux[activation]) == 2392.5625 and fceux[activation][0x57] == 0
        evidence["activated_foot_probe"] = dict(frame=activation, tile=35, nibble=14, x_before_stop=2393.5625,
                                                x_after_stop=2392.5625)
    return evidence


def collect():
    verify_parent()
    run, activation, traces, floors, evidence = native()
    replays = {}
    for name, (episode, label) in SELECTED.items():
        movie = HERE / "candidates" / f"{label}.fm2"
        frame = activation[episode]
        checkpoints = (frame - 1, frame, 16163, floors[episode]["frame"], DEADLINE)
        replays[name] = verify_replay(name, movie, run["candidate_sha256"][f"{episode}.fm2"], traces[episode], checkpoints)
    return {**evidence, "replays": replays}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    path = HERE / "evidence.json"
    payload = json.dumps(collect(), indent=2) + "\n"
    if args.write:
        path.write_text(payload)
    else:
        assert path.read_text() == payload
    print("E168 native state and FCEUX evidence verified.")


if __name__ == "__main__":
    main()
