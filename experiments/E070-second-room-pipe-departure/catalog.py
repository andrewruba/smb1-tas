#!/usr/bin/env python3
"""Reproduce compact evidence from the completed E070 and E065 observations."""
import argparse
from collections import Counter
import csv
import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
LOCAL = ROOT / "local/experiments/E070"
DONOR = ROOT / "local/experiments/E065/official-001"
WITNESS = "alternate-30-launch15942-hold13-turn0"


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def rows(path):
    with path.open() as source:
        yield from csv.DictReader(source)


def pinned(name):
    definition = json.loads((HERE / name).read_text())
    for path, digest in definition["sha256"].items():
        assert sha(ROOT / path) == digest, path
    return definition


def x_position(ram):
    return 256 * ram[0x6d] + ram[0x86] + (ram[0x400] >> 4) / 16


def point(row):
    return {
        "episode": row["episode_id"], "frame": int(row["frame"]),
        "x": 256 * int(row["x_page"]) + int(row["x"]) + (int(row["x_sub"]) >> 4) / 16,
        "y": int(row["y"]), "speed": int(row["speed"]),
    }


def donor_comparison():
    events = {}
    frames = {}
    for row in rows(DONOR / "trace.csv"):
        frame = int(row["frame"])
        if frame > 33120:
            break
        ram = bytes.fromhex(row["ram_hex"])
        if tuple(ram[a] for a in (0x75f, 0x75c, 0x770, 0x772, 0x74e)) != (7, 3, 1, 3, 3):
            continue
        ready = (ram[0x0e], ram[0x750], ram[0x751], ram[0x6d])
        if ready == (8, 229, 7, 7):
            events.setdefault("second_room", frame)
        if ready == (3, 101, 12, 9):
            events.setdefault("raised_pipe", frame)
        if ready == (8, 101, 12, 12):
            events.setdefault("fish_room", frame)
        if frame in (32915, 32916):
            frames[frame] = ram
    assert events == {"second_room": 32256, "raised_pipe": 32950, "fish_room": 33120}
    stomp_frame = 32916
    before, after = frames[stomp_frame - 1], frames[stomp_frame]
    changed_slots = [slot for slot in range(5)
                     if before[0x0f + slot] and after[0x0f + slot]
                     and before[0x16 + slot] == 14 and after[0x16 + slot] == 0]
    assert changed_slots == [2] and before[0x9f] != 252 and after[0x9f] == 252
    slot = changed_slots[0]
    elapsed = events["fish_room"] - events["second_room"]
    return dict(events=events, elapsed=elapsed, r000_elapsed=16354 - 15917,
                later_paratroopa=dict(
                    frame=stomp_frame, previous_completed_frame=stomp_frame - 1,
                    slot=slot, x_before=256 * before[0x6e + slot] + before[0x87 + slot]
                        + (before[0x401 + slot] >> 4) / 16,
                    y_before=before[0xcf + slot],
                    mario_x=x_position(after), mario_y=after[0xce], mario_vertical_speed=-4,
                    updates_to_pipe=events["raised_pipe"] - stomp_frame,
                    exact_transfer_stomp_deadline=16183 - (events["raised_pipe"] - stomp_frame),
                ))


def catalog():
    pinned("definition.json")
    verification = pinned("definition-verification.json")
    native = LOCAL / "arrival-pipe-001"
    fceux = LOCAL / "arrival-pipe-fceux-001"
    report = json.loads((native / "run.json").read_text())
    assert report["status"] == "complete" and report["distinct_movie_count"] == 776
    for name, digest in report["outputs_sha256"].items():
        assert sha(native / name) == digest
    events = list(rows(native / "milestones.csv"))
    counts = Counter(row["milestone_id"] for row in events)
    assert counts == {"arrival_pipe_jump": 644, "low_floor": 278, "first_following_pipe": 7,
                      "raised_pipe_entry": 1, "fish_room_ready": 1}
    floor = {r["episode_id"]: int(r["frame"]) for r in events if r["milestone_id"] == "low_floor"}
    support = [point(r) for r in events if r["milestone_id"] == "first_following_pipe"]
    assert all(s["frame"] < floor.get(s["episode"], 16421) and s["speed"] == 40 for s in support[1:])
    baseline = {r["milestone_id"]: int(r["frame"]) for r in events if r["episode_id"] == "baseline"}
    assert baseline == {"low_floor": 15954, "first_following_pipe": 15971,
                        "raised_pipe_entry": 16184, "fish_room_ready": 16354}
    measurement = json.loads((fceux / "measurement.json").read_text())
    selected = HERE / "candidates/arrival-pipe-direct.fm2"
    assert measurement["status"] == "complete" and measurement["events"]["lua_start"] == 0
    assert sha(selected) == measurement["hashes"]["movie"] == report["candidate_sha256"][f"{WITNESS}.fm2"]
    assert sha(fceux / "trace.csv") == measurement["trace_sha256"]
    trace = {int(row["frame"]): row for row in rows(fceux / "trace.csv")}
    assert max(trace) == verification["completed_frame_limit"]
    assert not any(
        tuple(r[k] for k in ("world", "level", "mode", "task", "engine", "area_type",
                              "area_pointer", "entrance_page", "x_page"))
        == ("7", "3", "1", "3", "8", "3", "101", "12", "12") for r in trace.values()
    )
    addresses = {
        "world": 0x75f, "level": 0x75c, "mode": 0x770, "task": 0x772, "engine": 0x0e,
        "area_type": 0x74e, "area_pointer": 0x750, "entrance_page": 0x751,
        "x_page": 0x6d, "x": 0x86, "x_sub": 0x400, "x_speed": 0x57, "x_force": 0x705,
        "y": 0xce, "camera_page": 0x71a, "camera_x": 0x71c, "interval": 0x77f,
        "end_timer": 0x7a1, "saved_pad": 0x6fc,
    }
    compared = []
    checkpoints = []
    for row in rows(native / "trace.csv"):
        if row["episode_id"] != WITNESS:
            continue
        frame, ram = int(row["frame"]), bytes.fromhex(row["ram_hex"])
        assert all(int(trace[frame][key]) == ram[address] for key, address in addresses.items()), frame
        compared.append(frame)
        if frame in (15941, 15942, 15975, 15976):
            checkpoints.append(dict(frame=frame, x=x_position(ram), y=ram[0xce], speed=ram[0x57],
                                    facing=ram[0x33], pose=ram[0x1d]))
    assert compared == [f for first, last in verification["comparison_windows"] for f in range(first, last + 1)]
    return dict(native=dict(counters=report["counters"], counts=dict(counts),
                            baseline=baseline, first_support=support),
                fceux=dict(completed_frames=max(trace), comparisons=len(compared) * len(addresses),
                           checkpoints=checkpoints, movie_sha256=sha(selected),
                           trace_sha256=measurement["trace_sha256"]),
                minimum_a_comparison=donor_comparison())


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    path = HERE / "evidence.json"
    payload = json.dumps(catalog(), indent=2) + "\n"
    if args.write:
        path.write_text(payload)
    else:
        assert path.read_text() == payload
    print("E070 native, original-start and minimum-A evidence checked.")
