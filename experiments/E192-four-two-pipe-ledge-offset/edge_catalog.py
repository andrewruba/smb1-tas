#!/usr/bin/env python3
"""Check the ledge-foot replay and the remaining horizontal timing margin."""

from collections import Counter
import json

from catalog import replay, snapshot
from edge import BRANCH
from ledge import END, OUT, SCOUT_END, digest, rows


WITNESS = "l7083x2-c4"
TARGET_X = 1336.625


def relaxed_x(x, remaining):
    positions = {0: round(x * 16)}
    for _ in range(remaining):
        advanced = {0: max(positions.values()) + 16}
        for speed, position in positions.items():
            faster = min(speed + 2, 40)
            advanced[faster] = max(advanced.get(faster, position), position + faster)
        positions = advanced
    return max(positions.values()) / 16


def collect():
    folder = OUT / "edge-001"
    manifest = folder / "run.json"
    run = json.loads(manifest.read_text())
    assert run["status"] == "complete" and run["counters"]["control_replays"] == 1
    milestones, trace = folder / "milestones.csv", folder / "trace.csv"
    assert all(digest(path) == run["outputs_sha256"][path.name] for path in (milestones, trace))
    events = [row for row in rows(milestones) if row["episode_id"] != "baseline"]
    foot = {row["episode_id"]: snapshot(row) for row in events if row["milestone_id"] == "early-foot"}
    live = {row["episode_id"]: snapshot(row) for row in events if row["milestone_id"] == "live-end"}
    furthest_contact = max(foot.values(), key=lambda sample: sample["x"])
    best_end = max(foot, key=lambda episode: live[episode]["x"])
    assert best_end == WITNESS

    native, second_contact_x = {}, Counter()
    for row in rows(trace):
        episode, frame = row["episode_id"], int(row["frame"])
        if episode == WITNESS:
            native[frame] = row
        if frame == 7091 and episode in foot:
            sample = snapshot(row)
            if sample["side_timer"] == 16 and sample["y"] == 121:
                second_contact_x[int(sample["x"])] += 1

    to_gate = relaxed_x(furthest_contact["x"], END - furthest_contact["frame"])
    from_end = live[best_end]["x"] + (END - SCOUT_END) * 2.5
    return dict(manifest_sha256=digest(manifest), trace_sha256=digest(trace),
                changed_histories=run["distinct_movie_count"] - 1,
                emulated_updates=run["counters"]["emulated_frames"],
                milestones=dict(Counter(row["milestone_id"] for row in events)),
                second_correction_post_x=dict(sorted(second_contact_x.items())),
                eastmost_early_foot=furthest_contact,
                projected_relaxed_x=to_gate, projected_relaxed_miss=TARGET_X - to_gate,
                projected_full_speed_from_end=from_end, projected_full_speed_miss=TARGET_X - from_end,
                replay=replay("delayed-ledge-foot", WITNESS, (7079, 7088, 7089, 7090, 7091, 7100),
                              run, native, first=BRANCH))


if __name__ == "__main__":
    print(json.dumps(collect(), indent=2))
