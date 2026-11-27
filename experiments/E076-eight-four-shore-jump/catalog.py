#!/usr/bin/env python3
"""Reproduce the direct crossing and its pinned FCEUX timing evidence."""

import argparse
from collections import Counter
import csv
from hashlib import sha256
import json
from pathlib import Path


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
LOCAL = ROOT / "local/experiments/E076"
CROSS = LOCAL / "cross-001"
REPLAY = LOCAL / "direct-shore-fceux-001"
REFERENCE = ROOT / "local/experiments/E001/calibration-001/baseline-a"
COMMON = {
    "world": 0x75F, "level": 0x75C, "mode": 0x770, "task": 0x772, "engine": 0x0E,
    "area_type": 0x74E, "area_pointer": 0x750, "entrance_page": 0x751,
    "x_page": 0x6D, "x": 0x86, "x_sub": 0x400, "x_speed": 0x57, "x_force": 0x705,
    "y": 0xCE, "camera_page": 0x71A, "camera_x": 0x71C, "interval": 0x77F,
    "end_timer": 0x7A1, "saved_pad": 0x6FC,
}
SEAM = (15646, 15647, 15665, 15666, 15703, 15746, 15747)
NEXT_ROOM = {"world": "7", "level": "3", "mode": "1", "task": "3", "engine": "8",
             "area_type": "3", "area_pointer": "229", "entrance_page": "7", "x_page": "7"}


def rows(path):
    with path.open() as source:
        yield from csv.DictReader(source)


def load(path):
    return json.loads(path.read_text())


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def pins(filename):
    definition = load(HERE / filename)
    for path, expected in definition["sha256"].items():
        assert digest(ROOT / path) == expected, path
    return definition


def point(frame, state):
    return {"frame": frame, "x": state[0x6D] * 256 + state[0x86] + state[0x400] / 256,
            "y": state[0xCE], "pose": state[0x1D], "speed": state[0x57],
            "platform_contact": state[0x3A6], "platform_carry": state[0x3A1],
            "pipe_timer": state[0x6DE]}


def collect():
    definition = pins("definition.json")
    validation = pins("definition-validation.json")
    report = load(CROSS / "run.json")
    counters = report["counters"]
    assert report["status"] == "complete" and counters["control_replays"] == 1
    assert counters["emulated_frames"] == definition["max_emulated_frames"]
    assert counters["episodes"] == definition["changed_histories"] + 1
    for filename, expected in report["outputs_sha256"].items():
        assert digest(CROSS / filename) == expected, filename
    events = list(rows(CROSS / "milestones.csv"))
    events_by_frame = {}
    for milestone in ("platform_support", "right_shore", "first_pipe", "second_room"):
        events_by_frame[milestone] = dict(sorted(Counter(int(row["frame"]) for row in events
                                                         if row["milestone_id"] == milestone).items()))
    platforms = {row["episode_id"] for row in events if row["milestone_id"] == "platform_support"}
    shores = {row["episode_id"] for row in events if row["milestone_id"] == "right_shore"}
    assert events_by_frame["second_room"] == {15917: 28}
    assert len(shores - platforms) == 27
    selected = validation["selected"]
    movie = HERE / "candidates/direct-shore.fm2"
    assert report["candidate_sha256"][f"{selected}.fm2"] == digest(movie)
    fceux = load(REPLAY / "measurement.json")
    reference = load(REFERENCE / "measurement.json")
    assert fceux["status"] == "complete" and fceux["full_completion"]
    assert fceux["hashes"]["movie"] == digest(movie)
    assert fceux["trace_sha256"] == digest(REPLAY / "trace.csv")
    for field in ("events", "underwater_ready_frame", "published_convention_frame"):
        assert fceux[field] == reference[field], field
    assert fceux["published_convention_frame"] == 17868
    replay = {int(row["frame"]): row for row in rows(REPLAY / "trace.csv")}
    assert max(replay) == validation["through"]
    readiness = next(frame for frame, row in replay.items()
                     if all(row[field] == value for field, value in NEXT_ROOM.items()))
    assert readiness == 15917

    captures = {}
    for frame in (17867, 17868, 17869):
        filename = f"frame-{frame}.png"
        assert (REPLAY / filename).read_bytes() == (REFERENCE / filename).read_bytes()
        captures[str(frame)] = digest(REPLAY / filename)

    checked = []
    states = {"baseline": {}, selected: {}}
    for row in rows(CROSS / "trace.csv"):
        episode = row["episode_id"]
        if episode not in states:
            continue
        frame = int(row["frame"])
        ram = bytes.fromhex(row["ram_hex"])
        if episode == selected:
            assert all(int(replay[frame][field]) == ram[address] for field, address in COMMON.items()), frame
            assert ram[0x3A6] == 255 and ram[0x3A1] == 0, frame
            checked.append(frame)
        if frame in SEAM:
            states[episode][frame] = point(frame, ram)
    first, last = validation["compare"]
    assert checked == list(range(first, last + 1))
    assert states[selected][15703] == states["baseline"][15703]

    return {"native_counters": counters, "milestones": events_by_frame, "direct_crossings": len(shores - platforms),
            "selected": selected, "checkpoints": states, "fceux": {
                "comparisons": len(checked) * len(COMMON), "through": max(replay), "second_room": readiness,
                "water_control": fceux["underwater_ready_frame"], "internal_axe": fceux["events"]["axe_handler"],
                "displayed_finish": fceux["published_convention_frame"], "ending": fceux["events"]["late_ending"],
                "trace_sha256": fceux["trace_sha256"], "identical_endpoint_images": captures,
            }}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    target = HERE / "evidence.json"
    content = json.dumps(collect(), indent=2) + "\n"
    if args.write:
        target.write_text(content)
    else:
        assert target.read_text() == content
    print("E076 crossing and complete pinned replay agree with the retained evidence.")
