#!/usr/bin/env python3
"""Verify E087's local runs and emit compact original-start replay evidence."""
from collections import Counter, defaultdict
import csv
from hashlib import sha256
import json
from pathlib import Path

from rebound import OUT


BATCHES = {
    "early": 544, "middle": 544, "stock-clock": 544, "retime": 510, "roof": 351,
    "turn-early": 413, "turn-middle": 413, "turn-late": 413,
    "turn-early-face-left": 413, "turn-middle-face-left": 413, "entry": 660,
}
REPLAYS = {
    "earliest": ("stock-clock", "two-3579-a-h1-g4-lr2", (3587, 3590, 3594, 3635)),
    "retime": ("retime", "f3599l2-f3607l2", (3635, 3662)),
    "right-pipe": ("roof", "j3662h1", (3698, 3699)),
    "early-warp": ("turn-early", "jump3699-run-h1-d2", (3699, 3713, 3740)),
}
FIELDS = {
    "world": 0x75f, "level": 0x75c, "mode": 0x770, "task": 0x772, "engine": 0x0e,
    "x_page": 0x6d, "x": 0x86, "x_sub": 0x400, "x_speed": 0x57, "x_force": 0x705,
    "y": 0xce, "state": 0x1d, "facing": 0x33, "moving": 0x45, "y_speed": 0x9f,
    "camera_page": 0x71a, "camera_x": 0x71c, "collision": 0x490,
    "side_timer": 0x785, "saved_pad": 0x6fc,
}


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def rows(path):
    with path.open() as stream:
        yield from csv.DictReader(stream)


def native_dir(name):
    return OUT / f"{name}-001"


def batch(name, changed):
    directory = native_dir(name)
    run = json.loads((directory / "run.json").read_text())
    assert run["status"] == "complete" and not run["source"]["dirty"]
    assert run["counters"]["episodes"] == run["distinct_movie_count"] == changed + 1
    assert run["counters"]["control_replays"] == 1
    for filename in ("trace.csv", "milestones.csv", "episodes.csv"):
        assert digest(directory / filename) == run["outputs_sha256"][filename]
    milestones = defaultdict(Counter)
    for row in rows(directory / "milestones.csv"):
        if row["episode_id"] != "baseline":
            milestones[row["milestone_id"]][row["frame"]] += 1
    return dict(changed=changed, source=run["source"], counters=run["counters"],
                milestones=milestones, outputs_sha256=run["outputs_sha256"])


def pose(frame, sample):
    raw_speed = int(sample["x_speed"])
    speed = raw_speed - 256 if raw_speed >= 128 else raw_speed
    return dict(frame=frame, x=256 * int(sample["x_page"]) + int(sample["x"]) + int(sample["x_sub"]) / 256,
                y=int(sample["y"]), speed=speed, engine=int(sample["engine"]),
                camera=256 * int(sample["camera_page"]) + int(sample["camera_x"]))


def replay(name, source, episode, checkpoints):
    directory = OUT / f"fceux-{name}-001"
    verification = json.loads((directory / "validation.json").read_text())
    trace = directory / "trace.csv"
    native = native_dir(source)
    expected = {int(row["frame"]): bytes.fromhex(row["ram_hex"])
                for row in rows(native / "trace.csv") if row["episode_id"] == episode}
    assert verification["status"] == "complete"
    assert digest(trace) == verification["trace_sha256"]
    assert digest(native / "candidates" / f"{episode}.fm2") == verification["hashes"]["movie"]
    samples = []
    compared = 0
    for row in rows(trace):
        frame = int(row["frame"])
        if frame in expected:
            ram = expected[frame]
            assert all(int(row[field]) == ram[address] for field, address in FIELDS.items())
            compared += 1
        if frame in checkpoints:
            samples.append(pose(frame, row))
    assert compared > 0 and len(samples) == len(checkpoints)
    return dict(episode=episode, fields_compared=compared * len(FIELDS), samples=samples,
                settings=verification["settings"], hashes=verification["hashes"],
                trace_sha256=verification["trace_sha256"])


def timing(name):
    directory = OUT / f"fceux-{name}-001"
    info = json.loads((directory / "measurement.json").read_text())
    trace = directory / "trace.csv"
    assert info["status"] == "complete" and digest(trace) == info["trace_sha256"]
    assert digest(Path(info["movie"])) == info["hashes"]["movie"]
    pipe = ready = death = None
    for row in rows(trace):
        if (row["world"], row["level"], row["mode"], row["task"]) != ("3", "0", "1", "3"):
            continue
        frame = int(row["frame"])
        engine = row["engine"]
        if pipe is None and engine == "3":
            pipe = pose(frame, row)
        if ready is None and (engine, row["area_type"], row["area_pointer"],
                              row["entrance_page"], row["x_page"]) == ("8", "1", "194", "6", "0"):
            ready = pose(frame, row)
        if ready is not None and death is None and engine == "11":
            death = pose(frame, row)
    assert pipe is not None and ready is not None
    screenshots = {path.name: digest(path) for path in sorted(directory.glob("frame-*.png"))}
    return dict(pipe=pipe, ready=ready, first_4_1_death=death, screenshots_sha256=screenshots,
                **{key: info[key] for key in ("settings", "hashes", "trace_sha256", "events",
                                              "published_convention_frame", "full_completion")})


def bill_history():
    cases = {"R000": "r000-002", "entry-3772": "tie-3772-001", "entry-3774": "tie-3774-001"}
    results = {}
    for label, name in cases.items():
        directory = OUT / f"bill-history-{name}"
        info = json.loads((directory / "validation.json").read_text())
        trace = directory / "trace.csv"
        data = list(rows(trace))
        assert info["status"] == "complete" and digest(trace) == info["trace_sha256"]
        assert len(data) == 366 and len(data[0]) == 98
        assert (int(data[0]["frame"]), int(data[-1]["frame"])) == (12080, 12445)
        results[label] = {key: info[key] for key in ("hashes", "settings", "trace_sha256")}
    assert len({result["trace_sha256"] for result in results.values()}) == 1
    return dict(frames=366, fields_including_frame=98, sample_start=12080,
                sample_end=12445, replays=results)


if __name__ == "__main__":
    print(json.dumps(dict(changed=sum(BATCHES.values()),
                          batches={name: batch(name, count) for name, count in BATCHES.items()},
                          partial_replays={name: replay(name, *args) for name, args in REPLAYS.items()},
                          full_replays={name: timing(name) for name in
                                        ("entry-3771", "entry-3772", "entry-3773", "entry-3774")},
                          bill_history=bill_history()), indent=2))
