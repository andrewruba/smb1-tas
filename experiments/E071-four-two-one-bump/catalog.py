#!/usr/bin/env python3
"""Verify and summarize the selected E071 inputs and read-only observations."""
import argparse
from collections import Counter
import csv
from hashlib import sha256
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
LOCAL = ROOT / "local/experiments/E071"
UPPER = "j6939-h18-next6970-hold9"
ADDRESSES = {
    "world": 0x75F, "level": 0x75C, "mode": 0x770, "task": 0x772, "engine": 0x0E,
    "area_type": 0x74E, "area_pointer": 0x750, "entrance_page": 0x751,
    "x_page": 0x6D, "x": 0x86, "x_sub": 0x400, "x_speed": 0x57, "x_force": 0x705,
    "y": 0xCE, "camera_page": 0x71A, "camera_x": 0x71C, "interval": 0x77F,
    "end_timer": 0x7A1, "saved_pad": 0x6FC,
}


def digest(path):
    with path.open("rb") as source:
        return sha256(source.read()).hexdigest()


def rows(path):
    with path.open() as source:
        yield from csv.DictReader(source)


def load(path):
    return json.loads(path.read_text())


def pins(name):
    plan = load(HERE / name)
    for path, checksum in plan["sha256"].items():
        assert digest(ROOT / path) == checksum, path
    return plan


def state(episode, frame, ram):
    x_integer = 256 * ram[0x6D] + ram[0x86]
    x = x_integer + (ram[0x400] >> 4) / 16
    camera = 256 * ram[0x71A] + ram[0x71C]
    return dict(episode=episode, frame=frame, x=x, y=ram[0xCE], speed=ram[0x57],
                pose=ram[0x1D], camera=camera, separation=x - camera,
                side_timer=ram[0x785], engine=ram[0x0E], pointer=ram[0x750],
                entrance=ram[0x751])


def native(name, expected_counts, selected, terminal_ids, trace_frames=None):
    path = LOCAL / name
    run = load(path / "run.json")
    assert run["status"] == "complete", name
    assert run["counters"]["control_replays"] == 1, name
    for file, checksum in run["outputs_sha256"].items():
        assert digest(path / file) == checksum, (name, file)
    for episode, filename in selected.items():
        checksum = digest(HERE / "candidates" / filename)
        assert checksum == run["candidate_sha256"][f"{episode}.fm2"], filename

    observations = list(rows(path / "milestones.csv"))
    counts = Counter(row["milestone_id"] for row in observations)
    assert counts == expected_counts, (name, counts)
    milestones = [
        dict(milestone=row["milestone_id"], **state(row["episode_id"], int(row["frame"]),
                                                   bytes.fromhex(row["ram_hex"])))
        for row in observations if row["episode_id"] in selected
    ]
    terminal = [
        state(row["episode_id"], int(row["end_frame"]), bytes.fromhex(row["terminal_ram_hex"]))
        for row in rows(path / "episodes.csv") if row["episode_id"] in terminal_ids
    ]
    traces = []
    if trace_frames:
        for row in rows(path / "trace.csv"):
            episode, frame = row["episode_id"], int(row["frame"])
            if frame in trace_frames.get(episode, ()):
                traces.append(state(episode, frame, bytes.fromhex(row["ram_hex"])))
    return dict(counters=run["counters"], distinct_movies=run["distinct_movie_count"],
                counts=dict(counts), selected_milestones=milestones, terminal=terminal,
                traced_points=traces)


def independent_replay(plan):
    fceux = LOCAL / "over-block-fceux-001"
    measurement = load(fceux / "measurement.json")
    movie = HERE / plan["movie"]
    assert measurement["status"] == "complete" and measurement["events"]["lua_start"] == 0
    assert digest(movie) == measurement["hashes"]["movie"]
    assert digest(fceux / "trace.csv") == measurement["trace_sha256"]
    trace = {int(row["frame"]): row for row in rows(fceux / "trace.csv")}
    assert max(trace) == plan["through"]
    compared = []
    for row in rows(LOCAL / "over-block-001/trace.csv"):
        if row["episode_id"] != UPPER:
            continue
        frame, ram = int(row["frame"]), bytes.fromhex(row["ram_hex"])
        assert all(int(trace[frame][key]) == ram[address] for key, address in ADDRESSES.items()), frame
        compared.append(frame)
    assert compared == [frame for first, last in plan["comparison_windows"] for frame in range(first, last + 1)]
    return dict(completed_frames=max(trace), comparisons=len(compared) * len(ADDRESSES),
                movie_sha256=digest(movie), trace_sha256=measurement["trace_sha256"])


def collect():
    pins("definition.json")
    pins("definition-upper.json")
    plan = pins("definition-first-pipe.json")
    pins("definition-tall-pipe.json")
    pins("definition-recovery.json")
    return dict(
        lower=native("under-block-001", {"under_block": 97, "pit_lip_jump": 72, "far_floor_left": 61},
                     {"transfer-two-bump-control": "transferred-control.fm2"},
                     ("baseline", "transfer-two-bump-control", "under-block-j6968-h10")),
        upper=native("over-block-001", {"clear_west_edge": 447, "top_of_coin_blocks": 431,
                                      "jump_off_coin_blocks": 312, "far_floor": 312},
                     {UPPER: "over-block.fm2"}, ("baseline", UPPER)),
        fceux=independent_replay(plan["fceux"]),
        first_pipe=native("first-pipe-001", {"first_pipe_clear": 30, "raised_blocks_ground": 5},
                          {"j7058-h26": "first-pipe.fm2"}, ("j7058-h26",)),
        tall_pipe=native("tall-pipe-001", {"tall_pipe_ground": 2, "west_source_approach": 30},
                         {"j7095-h14-prep0": "tall-pipe.fm2"},
                         ("j7095-h14-prep0", "j7095-h21-prep0"),
                         {"j7095-h14-prep0": (7144, 7145, 7146),
                          "j7095-h21-prep0": (7145, 7147, 7148, 7149)}),
        recovery=native("first-bump-recovery-001", {"wall_contact": 241, "initial_running_recovery": 123,
                                                    "raised_floor_approach": 116},
                        {}, ("baseline", "j6774-c6-r6792-l2-next1"),
                        {"baseline": (6785, 6800, 6812),
                         "j6774-c6-r6792-l2-next1": (6785, 6800, 6812)}),
    )


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    dest = HERE / "evidence.json"
    payload = json.dumps(collect(), indent=2) + "\n"
    if args.write:
        dest.write_text(payload)
    else:
        assert dest.read_text() == payload
    print("E071 original-start movies and compact evidence match their pins.")
