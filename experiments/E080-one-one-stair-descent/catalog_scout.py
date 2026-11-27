#!/usr/bin/env python3
"""Verify the three native stair scouts and reproduce their compact evidence."""

import argparse
from collections import Counter
import csv
from hashlib import sha256
import json
from pathlib import Path
import sys

from scout import BRANCH, END, OUT, PARENTS, ROOT, config

sys.path.insert(0, str(ROOT / "scripts"))
from try_inputs_v2 import export_episode, h, read_rows


LOCAL = ROOT / "local/experiments/E080"
EVIDENCE = Path(__file__).with_name("scout-evidence.json")


def digest(path):
    fingerprint = sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            fingerprint.update(chunk)
    return fingerprint.hexdigest()


def matches(ram, predicate):
    for address, expected in predicate.items():
        value = ram[int(address, 16)]
        if isinstance(expected, dict):
            if not expected["min"] <= value <= expected["max"]:
                return False
        elif value != expected:
            return False
    return True


def pose(episode, frame, ram):
    fraction = ram[0x400] / 256
    return {
        "episode": episode, "frame": frame,
        "x": ram[0x6D] * 256 + ram[0x86] + fraction, "x_fraction": fraction,
        "y": ram[0xCE], "engine": ram[0x0E], "state": ram[0x1D],
        "x_speed": int.from_bytes(ram[0x57:0x58], "little", signed=True),
        "force": ram[0x705], "moving": ram[0x45], "facing": ram[0x33],
        "side_timer": ram[0x785], "collision": ram[0x490],
        "clock": 100 * ram[0x7F8] + 10 * ram[0x7F9] + ram[0x7FA],
    }


def distributions(points):
    return dict(sorted(Counter(point["frame"] for point in points).items()))


def read_batch(name):
    folder = LOCAL / f"stair-{name}-001"
    report = json.loads((folder / "run.json").read_text())
    plan = config(name)
    assert report["status"] == "complete" and report["config"] == plan
    generated = OUT / f"stair-{name}.json"
    assert json.loads(generated.read_text()) == plan
    assert digest(generated) == report["hashes_sha256"]["config"]
    assert report["hashes_sha256"]["rom"] == h.ROM_SHA256
    for filename, expected in report["outputs_sha256"].items():
        assert digest(folder / filename) == expected, filename

    parent, parent_sha = PARENTS[name]
    parent_bytes, lines, indices, _ = h.read_movie(parent)
    assert sha256(parent_bytes).hexdigest() == report["hashes_sha256"]["movie"] == parent_sha
    trials = [{"id": "baseline", "edits": []}, *plan["trials"]]
    ids = [trial["id"] for trial in trials]
    assert {path.name for path in (folder / "candidates").iterdir()} == {episode + ".fm2" for episode in ids}
    hashes = {}
    for trial in trials:
        episode = trial["id"]
        filename = f"{episode}.fm2"
        expected = sha256(export_episode(lines, indices, trial)).hexdigest()
        assert digest(folder / "candidates" / filename) == expected, filename
        hashes[episode] = expected
    assert report["candidate_sha256"] == {f"{key}.fm2": value for key, value in hashes.items()}
    assert len(set(hashes.values())) == report["distinct_movie_count"] == len(ids) - 1
    noop, = (episode for episode in ids[1:] if hashes[episode] == parent_sha)
    changed = {episode for episode in ids if hashes[episode] != parent_sha}

    counters = report["counters"]
    assert counters == {"episodes": len(ids), "control_replays": 1,
                        "emulated_frames": plan["limits"]["max_emulated_frames"],
                        "comparison_frames": END - BRANCH}
    complete = dict(line.split("=") for line in (folder / "complete.txt").read_text().splitlines())
    assert complete == {"status": "ok", **{key: str(value) for key, value in counters.items()}}

    episodes = read_rows(folder / "episodes.csv")
    assert [row["episode_id"] for row in episodes] == ids
    terminal = {}
    for row in episodes:
        assert int(row["branch_frame"]) == BRANCH and int(row["end_frame"]) == END
        assert not row["first_failure_frame"] and not row["first_failure_engine"]
        terminal[row["episode_id"]] = bytes.fromhex(row["terminal_ram_hex"])

    definitions = {event["id"]: event for event in plan["milestones"]}
    events = {key: {} for key in definitions}
    checks = {}
    for row in read_rows(folder / "milestones.csv"):
        episode, event, frame = row["episode_id"], row["milestone_id"], int(row["frame"])
        definition = definitions[event]
        ram = bytes.fromhex(row["ram_hex"])
        assert len(ram) == 2048 and sha256(ram).hexdigest() == row["ram_sha256"]
        assert episode in hashes and episode not in events[event]
        assert definition["start_frame"] <= frame <= definition["end_frame"]
        assert matches(ram, definition["when"]), (episode, event)
        events[event][episode] = pose(episode, frame, ram)
        checks[(episode, frame)] = row["ram_sha256"]

    window, = plan["trace_windows"]
    frames = range(window["start_frame"], window["end_frame"] + 1)
    parent_ram, early_ground = {}, []
    expected_rows = iter((episode, frame) for episode in ids for frame in frames)
    trace_count = 0
    with (folder / "trace.csv").open() as stream:
        for row in csv.DictReader(stream):
            key = (row["episode_id"], int(row["frame"]))
            assert key == next(expected_rows), key
            episode, frame = key
            ram = bytes.fromhex(row["ram_hex"])
            assert len(ram) == 2048
            trace_count += 1
            if key in checks:
                assert sha256(ram).hexdigest() == checks[key]
            if frame == END:
                assert terminal[episode] == ram
            if episode == "baseline":
                parent_ram[frame] = ram
            if episode == noop:
                assert parent_ram[frame] == ram
            if (episode in changed and frame in (1284, 1285) and ram[0x0E] == 8 and
                    ram[0x1D] == 0 and ram[0xCE] == 176 and ram[0x6D] == 12 and ram[0x86] >= 85):
                early_ground.append(pose(episode, frame, ram))
    assert next(expected_rows, None) is None

    grabs = [point for episode, point in events["flag_grab"].items() if episode in changed]
    direct = [point for point in grabs if point["engine"] == 5]
    assert {point["episode"] for point in direct} == set(events["engine_five"]).intersection(changed)
    ordinary = [point for point in grabs if point["engine"] == 4]
    earliest = min(point["frame"] for point in ordinary)
    furthest_early = max((point for point in ordinary if point["frame"] == earliest),
                         key=lambda point: (point["x"], point["y"]))
    ground = [max((point for point in early_ground if point["frame"] == f),
                  key=lambda point: point["x"], default=None) for f in (1284, 1285)]
    return {
        "parent_sha256": parent_sha, "run_sha256": digest(folder / "run.json"),
        "explicit_entries": len(ids) - 1, "exact_parent_entry": noop,
        "distinct_changed_movies": len(changed), "counters": counters, "trace_rows": trace_count,
        "changed_milestones": {key: len(set(records) & changed) for key, records in events.items()},
        "parent_outcomes": {key: records["baseline"] for key, records in events.items() if "baseline" in records},
        "ordinary_grabs_by_frame": distributions(ordinary),
        "best_fraction_at_earliest_ordinary_grab": furthest_early,
        "ordinary_grabs_below_clock_370": sum(point["clock"] < 370 for point in ordinary),
        "changed_direct_grabs": direct,
        "furthest_changed_ground_at_1284_and_1285": ground,
    }, {hashes[episode] for episode in changed}


def collect():
    batches, changed = {}, set()
    for name in PARENTS:
        batch, hashes = read_batch(name)
        batches[name] = batch
        changed.update(hashes)
    return {
        "schema_version": 1, "branch_frame": BRANCH, "end_frame": END,
        "explicit_entries": sum(batch["explicit_entries"] for batch in batches.values()),
        "distinct_changed_movies": len(changed),
        "counters": {key: sum(batch["counters"][key] for batch in batches.values())
                     for key in batches["stock"]["counters"]},
        "trace_rows": sum(batch["trace_rows"] for batch in batches.values()),
        "batches": batches,
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true", help="Regenerate scout-evidence.json")
    args = parser.parse_args()
    rendered = json.dumps(collect(), indent=2) + "\n"
    if args.write:
        EVIDENCE.write_text(rendered)
    else:
        assert EVIDENCE.read_text() == rendered, "Retained scout evidence differs"
    print("E080 native stair-scout evidence verified.")
