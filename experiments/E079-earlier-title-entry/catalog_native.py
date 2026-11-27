#!/usr/bin/env python3
"""Verify the earlier title-entry batch and reproduce its compact native evidence."""

import argparse
from hashlib import sha256
import json
from pathlib import Path
import sys

from earlier_start import BRANCH, END, OUT, PARENT, PARENT_SHA, ROOT, config

sys.path.insert(0, str(ROOT / "scripts"))
from try_inputs_v2 import exports, h, read_rows, sha


BATCH = ROOT / "local/experiments/E079/start-001"
EVIDENCE = Path(__file__).with_name("native-evidence.json")
CHECKPOINTS = (196, 2486, END)
FRAME_COUNTER = 0x09
RNG = slice(0x7A7, 0x7AE)


def matches(ram, predicate):
    return all(ram[int(address, 16)] == value for address, value in predicate.items())


def group_snapshots(states):
    grouped = {}
    for episode, snapshot in states.items():
        grouped.setdefault(snapshot, []).append(episode)
    parent = states["baseline"]
    groups = []
    for snapshot, episodes in grouped.items():
        differences = [index for index, value in enumerate(snapshot) if parent[index] != value]
        group = {
            "episodes": episodes,
            "frame_counter": snapshot[FRAME_COUNTER],
            "rng_hex": snapshot[RNG].hex(),
            "ram_sha256": sha256(snapshot).hexdigest(),
            "different_bytes_from_parent": len(differences),
        }
        if len(differences) <= 16:
            group["different_addresses_from_parent"] = [f"{index:04x}" for index in differences]
        groups.append(group)
    return groups


def collect():
    plan = config()
    report = json.loads((BATCH / "run.json").read_text())
    assert report["status"] == "complete" and report["config"] == plan
    assert json.loads(OUT.read_text()) == plan
    for name, expected in report["outputs_sha256"].items():
        assert sha(BATCH / name) == expected, name
    assert sha(OUT) == report["hashes_sha256"]["config"]
    assert sha(PARENT) == report["hashes_sha256"]["movie"] == PARENT_SHA
    assert report["hashes_sha256"]["rom"] == h.ROM_SHA256

    _, lines, indices, _ = h.read_movie(PARENT)
    candidates = exports(plan, lines, indices)
    hashes = {f"{episode}.fm2": sha256(movie).hexdigest() for episode, movie in candidates.items()}
    assert report["candidate_sha256"] == hashes
    assert {file.name for file in (BATCH / "candidates").iterdir()} == set(hashes)
    for filename, expected in hashes.items():
        assert sha(BATCH / "candidates" / filename) == expected, filename
    distinct_movies = len(set(hashes.values()))
    assert distinct_movies == len(candidates) == report["distinct_movie_count"]

    counters = report["counters"]
    assert counters == {"episodes": len(candidates), "control_replays": 1,
                        "emulated_frames": plan["limits"]["max_emulated_frames"],
                        "comparison_frames": END - BRANCH}
    complete = dict(line.split("=") for line in (BATCH / "complete.txt").read_text().splitlines())
    assert complete == {"status": "ok", **{key: str(value) for key, value in counters.items()}}

    trace = {}
    for row in read_rows(BATCH / "trace.csv"):
        key = (row["episode_id"], int(row["frame"]))
        state = bytes.fromhex(row["ram_hex"])
        assert key not in trace and len(state) == 2048
        trace[key] = state
    traced_frames = [
        frame for window in plan["trace_windows"]
        for frame in range(window["start_frame"], window["end_frame"] + 1)
    ]
    assert set(trace) == {(episode, frame) for episode in candidates for frame in traced_frames}

    episodes = read_rows(BATCH / "episodes.csv")
    assert [row["episode_id"] for row in episodes] == list(candidates)
    failures, terminal = {}, {}
    for row in episodes:
        episode = row["episode_id"]
        assert int(row["branch_frame"]) == BRANCH and int(row["end_frame"]) == END
        terminal[episode] = bytes.fromhex(row["terminal_ram_hex"])
        assert len(terminal[episode]) == 2048
        failure = row["first_failure_frame"]
        if failure:
            frame = int(failure)
            failures[episode] = {
                "frame": frame, "engine": int(row["first_failure_engine"]),
                "full_ram_snapshot_retained": (episode, frame) in trace,
            }
        else:
            assert not row["first_failure_engine"]
    even = [f"start{frame}" for frame in range(34, 42, 2)]
    odd = [f"start{frame}" for frame in range(35, 42, 2)]
    assert set(failures) == set(odd)
    assert all(point["frame"] == 323 and point["engine"] == 11 for point in failures.values())

    definitions = {milestone["id"]: milestone for milestone in plan["milestones"]}
    timing = {episode: {} for episode in candidates}
    for row in read_rows(BATCH / "milestones.csv"):
        episode, name, frame = row["episode_id"], row["milestone_id"], int(row["frame"])
        state = bytes.fromhex(row["ram_hex"])
        assert name not in timing[episode]
        assert state == trace[(episode, frame)]
        assert sha256(state).hexdigest() == row["ram_sha256"]
        definition = definitions[name]
        assert definition["start_frame"] <= frame <= definition["end_frame"]
        assert matches(state, definition["when"]), (episode, name)
        timing[episode][name] = frame
    for episode, observed in timing.items():
        press = 42 if episode == "baseline" else int(episode.removeprefix("start"))
        expected = {"title_accept": press, "lives_timer_load": press + 8,
                    "lives_timer_tick": 51, "one_one_play": 196}
        if episode not in failures:
            expected["one_two_play"] = 2486
        assert observed == expected, episode

    late_frames = [frame for frame in traced_frames if frame >= 2479]
    assert all(trace[(episode, frame)] == trace[("baseline", frame)]
               for episode in even for frame in late_frames)
    assert all(trace[(episode, frame)] == trace[(odd[0], frame)]
               for episode in odd for frame in late_frames)
    assert all(trace[("baseline", frame)] != trace[(odd[0], frame)] for frame in late_frames)
    assert all(terminal[episode] == terminal["baseline"] for episode in even)
    assert all(terminal[episode] == terminal[odd[0]] for episode in odd)
    assert terminal["baseline"] != terminal[odd[0]]

    return {
        "schema_version": 1,
        "source_commit": report["source"]["commit"],
        "run_sha256": sha(BATCH / "run.json"),
        "parent_sha256": PARENT_SHA,
        "counters": counters,
        "distinct_changed_movies": distinct_movies - 1,
        "full_ram_trace_snapshots": len(trace),
        "episode_timing": timing,
        "first_failure_records": failures,
        "late_ram_equality": {
            "retained_frames": late_frames + [END],
            "parent_group": ["baseline", *even],
            "other_group": odd,
        },
        "ram_checkpoints": {
            frame: group_snapshots(terminal if frame == END else
                                   {episode: trace[(episode, frame)] for episode in candidates})
            for frame in CHECKPOINTS
        },
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true", help="Regenerate native-evidence.json")
    args = parser.parse_args()
    rendered = json.dumps(collect(), indent=2) + "\n"
    if args.write:
        EVIDENCE.write_text(rendered)
    else:
        assert EVIDENCE.read_text() == rendered, "Retained native evidence differs"
    print("E079 native title-entry evidence verified.")
