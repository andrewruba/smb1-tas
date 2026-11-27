#!/usr/bin/env python3
"""Verify the 1-1 input trials, selected timings and original-start replays."""
from collections import Counter, defaultdict
from hashlib import sha256
import json

from scout import HERE, OUT
from timing import SURFACES, digest, rows


FIXED = {"stair": 250, "ground-early-floor": 384, "ground-fast-floor": 640,
         "ground-stock-floor": 384, "timing": 17}
FIELDS = {
    "world": 0x75f, "level": 0x75c, "mode": 0x770, "task": 0x772, "engine": 0x0e,
    "x_page": 0x6d, "x": 0x86, "x_sub": 0x400, "x_speed": 0x57, "x_force": 0x705,
    "y": 0xce, "y_high": 0xb5, "state": 0x1d, "facing": 0x33, "moving": 0x45,
    "y_speed": 0x9f, "camera_page": 0x71a, "camera_x": 0x71c, "collision": 0x490,
    "side_timer": 0x785, "saved_pad": 0x6fc,
}


def fixed(name, count):
    directory = OUT / f"{name}-001"
    info = json.loads((directory / "run.json").read_text())
    assert info["status"] == "complete" and not info["source"]["dirty"]
    assert info["counters"]["episodes"] == count + 1 and info["counters"]["control_replays"] == 1
    for filename in ("trace.csv", "episodes.csv", "milestones.csv"):
        assert digest(directory / filename) == info["outputs_sha256"][filename]
    events = defaultdict(Counter)
    for row in rows(directory / "milestones.csv"):
        if row["episode_id"] != "baseline":
            events[row["milestone_id"]][int(row["frame"])] += 1
    return dict(source=info["source"], changed=count, counters=info["counters"], milestones=events,
                outputs_sha256=info["outputs_sha256"])


def adaptive(surface):
    directory = OUT / f"contact-{surface}-001"
    info = json.loads((directory / "run.json").read_text())
    assert info["status"] == "complete" and not info["source"]["dirty"]
    assert info["counters"]["controls"] == info["counters"]["seeds"] == 6
    for filename, expected in info["files_sha256"].items():
        assert digest(directory / filename) == expected
    grabs = list(rows(directory / "grabs.csv"))
    assert len(grabs) == info["counters"]["engine5"]
    return dict(source=info["source"], counters=info["counters"],
                direct_grabs=Counter(int(row["frame"]) for row in grabs),
                directions=sorted({int(row["moving"]) for row in grabs}),
                heights=sorted({int(row["y"]) for row in grabs}),
                largest_fraction=max((float(row["fraction"]) for row in grabs), default=None),
                files_sha256=info["files_sha256"], worker_sha256=info["worker_sha256"], seeds=info["seeds"])


def timing_results():
    selection = json.loads((OUT / "timing-selection.json").read_text())
    table = defaultdict(dict)
    for row in rows(OUT / "timing-001/milestones.csv"):
        episode, event, frame = row["episode_id"], row["milestone_id"], int(row["frame"])
        if event == "direct_flag" and episode in selection["selected"]:
            assert frame == selection["selected"][episode]["grab"]
            ram_hash = sha256(bytes.fromhex(row["ram_hex"])).hexdigest()
            assert ram_hash == selection["selected"][episode]["ram_sha256"]
        table[episode][event] = frame
    assert len(table) == 18
    return dict(selected=selection, events=table)


def position(ram):
    return dict(x=256 * ram[0x6d] + ram[0x86] + ram[0x400] / 256, y=ram[0xce],
                speed=int.from_bytes(ram[0x57:0x58], signed=True), force=ram[0x705],
                state=ram[0x1d], engine=ram[0x0e], moving=ram[0x45])


def surface_replay():
    directory = OUT / "fceux-surface-001"
    info = json.loads((directory / "validation.json").read_text())
    trace = directory / "trace.csv"
    assert info["status"] == "complete" and digest(trace) == info["trace_sha256"]
    assert digest(HERE / "candidates/faster-surface-start.fm2") == info["hashes"]["movie"]
    native = defaultdict(dict)
    for row in rows(OUT / "stair-001/trace.csv"):
        if row["episode_id"] in ("baseline", "combined-force-j1233h1-r0"):
            native[row["episode_id"]][int(row["frame"])] = bytes.fromhex(row["ram_hex"])
    changed = native["combined-force-j1233h1-r0"]
    counts = 0
    for row in rows(trace):
        frame = int(row["frame"])
        if frame in changed:
            assert all(int(row[name]) == changed[frame][address] for name, address in FIELDS.items())
            counts += len(FIELDS)
    checkpoints = (1070, 1072, 1081, 1176, 1177, 1231, 1278, 1281)
    return dict(hashes=info["hashes"], settings=info["settings"], trace_sha256=info["trace_sha256"],
                values_matched=counts, candidate={frame: position(changed[frame]) for frame in checkpoints},
                baseline={frame: position(native["baseline"][frame]) for frame in checkpoints})


def full_replay():
    directory = OUT / "fceux-finish-001"
    info = json.loads((directory / "measurement.json").read_text())
    assert info["status"] == "complete"
    assert digest(HERE / "candidates/quarter-pixel-low-grab.fm2") == info["hashes"]["movie"]
    trace = directory / "trace.csv"
    assert digest(trace) == info["trace_sha256"]
    ready = next(int(row["frame"]) for row in rows(trace) if all(row[key] == value for key, value in {
        "world": "0", "level": "1", "mode": "1", "task": "3", "engine": "8", "area_type": "2",
        "area_pointer": "192", "entrance_page": "0", "x_page": "0",
    }.items()))
    assert ready == 2486 and info["published_convention_frame"] == 17868
    assert info["events"]["axe_handler"] == 17867 and info["events"]["late_ending"] == 18757
    assert info["full_completion"]
    screenshots = {file.name: digest(file) for file in sorted(directory.glob("frame-*.png"))}
    reference = OUT.parent / "E001/calibration-001/baseline-a"
    for frame in (17867, 17868, 17869):
        name = f"frame-{frame}.png"
        assert screenshots[name] == digest(reference / name)
    return dict(one_two=ready, screenshots_sha256=screenshots,
                **{key: info[key] for key in ("hashes", "settings", "trace_sha256", "events",
                                             "full_completion", "published_convention_frame")})


if __name__ == "__main__":
    print(json.dumps(dict(fixed={name: fixed(name, count) for name, count in FIXED.items()},
                          adaptive={surface: adaptive(surface) for surface in SURFACES},
                          timing=timing_results(), surface_replay=surface_replay(),
                          full_replay=full_replay()), indent=2))
