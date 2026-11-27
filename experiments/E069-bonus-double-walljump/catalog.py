#!/usr/bin/env python3
"""Recheck the archived E069 comparisons and first-fall witness."""
import argparse
from collections import Counter
import csv
import json

from observe import HERE, ROOT, check, sha, verify

LOCAL = ROOT / "local/experiments/E069"
EPISODE = "right1-neutral2-launch678-hold18"


def rows(path):
    with path.open() as stream:
        yield from csv.DictReader(stream)


def pins(name):
    definition = json.loads((HERE / name).read_text())
    for path, digest in definition["sha256"].items():
        assert sha(ROOT / path) == digest, path
    return definition


def x_position(row):
    return 256 * int(row["x_page"]) + int(row["x"]) + (int(row["x_sub"]) >> 4) / 16


def point(row):
    return dict(frame=int(row["frame"]), x=x_position(row), y=int(row["y"]),
                speed=int(row["speed"]), pose=int(row["state"]))


def replay(kind):
    out = LOCAL / f"{kind}-001"
    report = json.loads((out / "run.json").read_text())
    assert report["status"] == "complete"
    for path, digest in report["output_sha256"].items():
        assert sha(out / path) == digest
    metadata = verify(out)
    trace = {int(row["frame"]): row for row in rows(out / "trace.csv")}
    found = {}

    def first(predicate):
        return next(f for f, row in trace.items() if predicate(row))

    found["bonus_control"] = first(lambda r: (r["world"], r["level"], r["engine"], r["area_type"],
                                               r["pointer"], r["entrance"])
                                    == ("0", "0", "8", "2", "165", "10"))
    found["side_pipe"] = first(lambda r: r["area_type"] == "2" and r["engine"] == "2")
    found["surface_control"] = first(lambda r: int(r["frame"]) > found["side_pipe"]
                                     and r["area_type"] == "1" and r["engine"] == "8")
    found["flag"] = first(lambda r: r["level"] == "0" and r["engine"] in ("4", "5"))
    found["six_interval_timer"] = first(lambda r: r["level"] == "0" and r["star_task"] == "4")
    found["1-2_control"] = first(lambda r: (r["world"], r["level"], r["mode"], r["task"],
                                           r["engine"], r["area_type"], r["x_page"])
                                 == ("0", "1", "1", "3", "8", "2", "0"))
    return dict(metadata=metadata, definition_commit=report["definition_commit"],
                events=found, trace_sha256=report["output_sha256"]["trace.csv"]), trace


def catalog():
    check()
    pins("definition-first-fall.json")
    verification = pins("definition-verification.json")
    baseline, base_trace = replay("baseline")
    donor, donor_trace = replay("donor")
    old = ROOT / "local/experiments/E025/fresh-r000-001/trace.csv"
    baseline_keys = ("world", "level", "mode", "task", "engine", "state", "x_page", "x",
                     "x_sub", "speed", "force", "y", "y_high", "y_speed", "facing",
                     "camera_page", "camera_x", "area_type", "interval", "star_task")
    old_pairs = 0
    for row in rows(old):
        frame = int(row["frame"])
        if frame in base_trace:
            assert all(row[key] == base_trace[frame][key] for key in baseline_keys), frame
            old_pairs += 1
    assert old_pairs == len(base_trace)
    donor["wall_contacts"] = [point(donor_trace[frame]) for frame in (708, 709, 741, 742)]
    assert [r["pose"] for r in donor["wall_contacts"]] == [0, 1, 0, 1]
    assert baseline["events"]["1-2_control"] == 2486
    assert donor["events"]["1-2_control"] == 2570

    pilot = LOCAL / "first-fall-001"
    report = json.loads((pilot / "run.json").read_text())
    assert report["status"] == "complete" and report["distinct_movie_count"] == 514
    for name, digest in report["outputs_sha256"].items():
        assert sha(pilot / name) == digest
    events = list(rows(pilot / "milestones.csv"))
    counts = Counter(row["milestone_id"] for row in events)
    assert counts == {"bottom_support": 514, "descending_wall_support": 26,
                      "ledge_support": 1, "bonus_exit": 1}
    assert {r["episode_id"] for r in events if r["milestone_id"] in ("ledge_support", "bonus_exit")} == {
        "baseline"
    }
    wall = next(row for row in events if row["episode_id"] == EPISODE
                and row["milestone_id"] == "descending_wall_support")
    assert (point(wall), int(wall["cached_speed"])) == (
        dict(frame=677, x=13.9375, y=128, speed=0, pose=0), 20
    )
    start_x = x_position(wall)
    optimistic_positions = {f: start_x + sum(min(2 * i, 24) / 16 for i in range(1, f - 676))
                            for f in range(678, 710)}
    first_ledge_frame = next(f for f, x in optimistic_positions.items() if x >= 52)
    end_x = optimistic_positions[first_ledge_frame] + (765 - first_ledge_frame) * 2.5

    fceux = LOCAL / "walljump-fceux-001"
    selected = HERE / "candidates/first-fall-walljump.fm2"
    measurement = json.loads((fceux / "measurement.json").read_text())
    assert measurement["status"] == "complete" and measurement["events"]["lua_start"] == 0
    assert sha(selected) == report["candidate_sha256"][f"{EPISODE}.fm2"] == measurement["hashes"]["movie"]
    assert sha(fceux / "trace.csv") == measurement["trace_sha256"]
    trace = {int(row["frame"]): row for row in rows(fceux / "trace.csv")}
    assert max(trace) == verification["completed_frame_limit"]
    addresses = {
        "world": 0x75f, "level": 0x75c, "mode": 0x770, "task": 0x772, "engine": 0x0e,
        "area_type": 0x74e, "area_pointer": 0x750, "entrance_page": 0x751,
        "x_page": 0x6d, "x": 0x86, "x_sub": 0x400, "x_speed": 0x57, "x_force": 0x705,
        "y": 0xce, "camera_page": 0x71a, "camera_x": 0x71c, "interval": 0x77f,
        "end_timer": 0x7a1, "saved_pad": 0x6fc,
    }
    transition = []
    compared = []
    for row in rows(pilot / "trace.csv"):
        if row["episode_id"] != EPISODE:
            continue
        frame = int(row["frame"])
        ram = bytes.fromhex(row["ram_hex"])
        assert all(int(trace[frame][key]) == ram[address] for key, address in addresses.items()), frame
        compared.append(frame)
        if frame in (676, 677, 678, 688):
            transition.append(dict(frame=frame, x=x_position(trace[frame]), y=ram[0xce],
                                   native_pose=ram[0x1d], native_y_speed=ram[0x9f],
                                   x_speed=ram[0x57]))
    assert compared == verification["comparison_frames"]
    return dict(original_start=dict(baseline=baseline, donor=donor),
                historical_baseline_values=old_pairs * len(baseline_keys),
                native_pilot=dict(counters=report["counters"], milestone_counts=dict(counts),
                                  verified_witness=EPISODE, transition=transition),
                verification=dict(frames=compared, fields_per_frame=len(addresses),
                                  movie_sha256=sha(selected), trace_sha256=measurement["trace_sha256"]),
                direct_flight_bound=dict(first_possible_ledge_frame=first_ledge_frame,
                                         maximum_x_on_707=optimistic_positions[707],
                                         maximum_x_on_765=end_x, required_pipe_x=195))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    payload = json.dumps(catalog(), indent=2) + "\n"
    path = HERE / "evidence.json"
    if args.write:
        path.write_text(payload)
    else:
        assert path.read_text() == payload
    print("E069 originals, pilot outputs and selected native/FCEUX comparison checked.")
