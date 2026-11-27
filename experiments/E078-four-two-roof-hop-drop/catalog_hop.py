#!/usr/bin/env python3
"""Verify the three initial roof-hop batches and reproduce their compact evidence."""

import argparse
import csv
from hashlib import sha256
import json
from pathlib import Path

from roof_hop import BRANCH, END, PARENT, PARENT_SHA, PREP, ROOT, WARP_ROOM, config


HERE = Path(__file__).resolve().parent
LOCAL = ROOT / "local/experiments/E078"
GATE = 7710
MOUTH_X = 812.9375
MAX_TRAVEL = 2.5
SUPPORT = ("right_pipe_support", "lower_support")


def rows(path):
    with path.open() as stream:
        return list(csv.DictReader(stream))


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def matches(ram, conditions):
    for address, expected in conditions.items():
        value = ram[int(address, 16)]
        if isinstance(expected, dict):
            if not expected["min"] <= value <= expected["max"]:
                return False
        elif value != expected:
            return False
    return True


def point(row, frame, ram):
    assert len(ram) == 2048, row["episode_id"]
    x = ram[0x6D] * 256 + ram[0x86] + ram[0x400] / 256
    return {
        "episode": row["episode_id"], "frame": frame, "x": x, "y": ram[0xCE],
        "x_speed": int.from_bytes(ram[0x57:0x58], "little", signed=True),
        "y_speed": int.from_bytes(ram[0x9F:0xA0], "little", signed=True),
        "facing": ram[0x33], "state": ram[0x1D], "force": ram[0x705],
        "camera": ram[0x71A] * 256 + ram[0x71C], "side_timer": ram[0x785],
        "ordinary_shortfall_px": x - MAX_TRAVEL * (GATE - frame) - MOUTH_X,
    }


def read_batch(prep):
    folder = LOCAL / f"hop-{prep}-001"
    manifest = json.loads((folder / "run.json").read_text())
    expected = config(prep)
    assert manifest["status"] == "complete" and manifest["config"] == expected
    assert manifest["hashes_sha256"]["movie"] == PARENT_SHA
    config_path = LOCAL / "generated" / f"roof-hop-{prep}.json"
    assert manifest["hashes_sha256"]["config"] == digest(config_path)
    assert json.loads(config_path.read_text()) == expected
    for filename, expected_hash in manifest["outputs_sha256"].items():
        assert digest(folder / filename) == expected_hash, filename

    trials = [trial["id"] for trial in expected["trials"]]
    counters = manifest["counters"]
    complete = dict(line.split("=") for line in (folder / "complete.txt").read_text().splitlines())
    assert complete == {"status": "ok", **{key: str(val) for key, val in counters.items()}}
    assert counters == {"episodes": len(trials) + 1, "control_replays": 1,
                        "emulated_frames": expected["limits"]["max_emulated_frames"],
                        "comparison_frames": END - BRANCH}, prep

    movie_hashes = manifest["candidate_sha256"]
    expected_names = {f"{trial}.fm2" for trial in ["baseline", *trials]}
    assert set(movie_hashes) == expected_names
    assert {path.name for path in (folder / "candidates").iterdir()} == expected_names
    for filename, expected_hash in movie_hashes.items():
        assert digest(folder / "candidates" / filename) == expected_hash, filename
    assert movie_hashes.pop("baseline.fm2") == PARENT_SHA
    assert manifest["distinct_movie_count"] == len(set(movie_hashes.values())) + 1
    assert PARENT_SHA not in movie_hashes.values()

    episode_rows = rows(folder / "episodes.csv")
    assert [row["episode_id"] for row in episode_rows] == ["baseline", *trials]
    controls, terminal, events = {}, [], {event["id"]: [] for event in expected["milestones"]}
    for row in episode_rows:
        assert int(row["branch_frame"]) == BRANCH and int(row["end_frame"]) == END
        state = bytes.fromhex(row["terminal_ram_hex"])
        assert not row["first_failure_frame"] and matches(state, WARP_ROOM), row["episode_id"]
        location = point(row, END, state)
        if row["episode_id"] == "baseline":
            controls["terminal"] = {**location, "ram_sha256": sha256(state).hexdigest()}
        else:
            terminal.append(location)

    milestones = {event["id"]: event for event in expected["milestones"]}
    seen = set()
    for row in rows(folder / "milestones.csv"):
        episode, name = row["episode_id"], row["milestone_id"]
        assert (episode, name) not in seen and f"{episode}.fm2" in expected_names
        seen.add((episode, name))
        state = bytes.fromhex(row["ram_hex"])
        frame = int(row["frame"])
        definition = milestones[name]
        assert definition["start_frame"] <= frame <= definition["end_frame"]
        assert matches(state, definition["when"]), (episode, name)
        assert sha256(state).hexdigest() == row["ram_sha256"]
        location = point(row, frame, state)
        if episode == "baseline":
            controls[name] = {**location, "ram_sha256": row["ram_sha256"]}
        else:
            events[name].append(location)

    assert set(controls) == {"terminal", "past_roof_edge", "under_roof_edge", "right_pipe_support"}
    return {
        "changed": len(trials),
        "native_updates": counters["emulated_frames"],
        "control_replays": counters["control_replays"],
        "control_comparison_frames": counters["comparison_frames"],
        "milestones": {name: len(points) for name, points in events.items()},
        "run_sha256": digest(folder / "run.json"),
    }, controls, events, terminal, set(movie_hashes.values())


def earliest(points):
    return min(points, key=lambda point: (point["frame"], point["x"], point["episode"]))


def nearest(points):
    return min(points, key=lambda point: (point["ordinary_shortfall_px"], point["episode"]))


def collect():
    assert digest(PARENT) == PARENT_SHA
    batches, controls, events, terminal, movie_hashes = {}, [], {}, [], set()
    for prep in PREP:
        batch, parent, changed_events, changed_terminal, hashes = read_batch(prep)
        batches[prep] = batch
        controls.append(parent)
        terminal.extend(changed_terminal)
        movie_hashes.update(hashes)
        for name, points in changed_events.items():
            events.setdefault(name, []).extend(points)
    assert all(parent == controls[0] for parent in controls)

    under = events["under_roof_edge"]
    leftward_under_lip = [point for point in under if point["x"] < 959 and point["x_speed"] < 0]
    support = [point for name in SUPPORT for point in events[name]]
    below_roof = [point for point in terminal if point["y"] >= 56]
    counters = ("changed", "native_updates", "control_replays", "control_comparison_frames")
    totals = {key: sum(batch[key] for batch in batches.values()) for key in counters}
    return {
        "schema_version": 1,
        "parent_sha256": PARENT_SHA,
        "branch_frame": BRANCH,
        "end_frame": END,
        "conditional_gate": {"frame": GATE, "mouth_max_x": MOUTH_X, "ordinary_pixels_per_frame": MAX_TRAVEL},
        "totals": {**totals, "distinct_changed_movies": len(movie_hashes),
                   "milestones": {name: len(points) for name, points in events.items()}},
        "batches": batches,
        "parent": controls[0],
        "earliest_under_roof_height": earliest(under),
        "earliest_leftward_under_lip": earliest(leftward_under_lip),
        "earliest_leftward_west_of_x958": earliest(point for point in leftward_under_lip if point["x"] < 958),
        "leftward_under_lip": {"milestones": len(leftward_under_lip),
                               "fastest_raw_left_speed": min(point["x_speed"] for point in leftward_under_lip)},
        "earliest_right_pipe_support": earliest(events["right_pipe_support"]),
        "support_screen": {"milestones": len(support), "closest": nearest(support),
                           "passing": sum(point["ordinary_shortfall_px"] <= 0 for point in support)},
        "terminal_below_roof_screen": {"states": len(below_roof), "closest": nearest(below_roof),
                                       "passing": sum(point["ordinary_shortfall_px"] <= 0 for point in below_roof)},
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true", help="Regenerate hop-evidence.json")
    args = parser.parse_args()
    evidence = HERE / "hop-evidence.json"
    rendered = json.dumps(collect(), indent=2) + "\n"
    if args.write:
        evidence.write_text(rendered)
    else:
        assert evidence.read_text() == rendered, "Retained hop evidence differs"
    print("E078 initial roof-hop evidence verified.")
