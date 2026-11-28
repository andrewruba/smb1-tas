#!/usr/bin/env python3
"""Rebuild the measured 8-3 floor catches and the return bound."""

from collections import Counter, defaultdict
import json

import drop
import recovery
import return_bound


def native(name, expected):
    folder = drop.OUT / name
    manifest_path = folder / "run.json"
    report = drop.load(manifest_path)
    assert report["status"] == "complete" and report["config"] == expected
    assert report["counters"]["control_replays"] == 1
    trace, marks = defaultdict(dict), defaultdict(dict)
    for filename, key, output in (("trace.csv", "frame", trace), ("milestones.csv", "milestone_id", marks)):
        path = folder / filename
        assert drop.digest(path) == report["outputs_sha256"][filename]
        for row in drop.rows(path):
            frame = int(row["frame"])
            entry = frame if key == "frame" else row[key]
            output[row["episode_id"]][entry] = frame, bytes.fromhex(row["ram_hex"])
    assert len(trace) == report["counters"]["episodes"]
    assert trace.pop("baseline") == trace.pop("stock-repeat")
    assert marks.pop("baseline", {}) == marks.pop("stock-repeat", {})
    summary = dict(episodes=len(trace), native_frames=report["counters"]["emulated_frames"],
                   manifest_sha256=drop.digest(manifest_path))
    return report, summary, trace, marks


def pinned(report, tag, archive, candidate, native_trace, first, last):
    path = drop.OUT / archive / "trace.csv"
    receipt = drop.load(path.parent / "validation.json")
    movie = drop.HERE / "candidates" / candidate
    runtime = drop.load(drop.ROOT / "toolchain.json")
    assert receipt["status"] == "complete" and receipt["trace_sha256"] == drop.digest(path)
    assert receipt["hashes"]["movie"] == drop.digest(movie) == report["candidate_sha256"][f"{tag}.fm2"]
    assert receipt["hashes"]["rom"] == runtime["baseline"]["rom_file_sha256"]
    assert receipt["hashes"]["emulator"] == runtime["fceux"]["binary_sha256"]
    trace = {int(row["frame"]): bytes.fromhex(row["ram_hex"]) for row in drop.rows(path)}
    assert list(trace) == list(range(first, last + 1))
    assert all(trace[frame] == ram for frame, ram in native_trace.values())
    return dict(matched_full_ram=len(native_trace), trace_sha256=receipt["trace_sha256"],
                movie_sha256=receipt["hashes"]["movie"])


def pose(sample):
    frame, ram = sample
    return dict(frame=frame, x=recovery.x(ram), y=ram[0xCE], y_page=ram[0xB5], state=ram[0x1D],
                speed=return_bound.signed(ram[0x57]), cached_speed=ram[0x700], sides=ram[0x490])


def catches():
    report, summary, trace, marks = native("drop-001", drop.config())
    foot = {tag: samples["lower-edge"] for tag, samples in marks.items() if "lower-edge" in samples}
    assert len(foot) == 70 and all("lower-inside" not in samples for samples in marks.values())
    tag = min(foot, key=lambda tag: (-recovery.x(foot[tag][1]), foot[tag][0], tag))
    assert tag == recovery.SEEDS["fast"][0]
    summary.update(catches=dict(sorted(Counter(frame for frame, _ in foot.values()).items())),
                   selected=dict(episode=tag, contact=pose(foot[tag]), then=pose(trace[tag][14454]),
                                 after=pose(trace[tag][14455])))
    summary["pinned"] = pinned(report, tag, "fceux-lower-catch-001", "lower-catch.fm2",
                               trace[tag], drop.BRANCH, drop.END)
    return summary


def returns(name):
    report, summary, trace, marks = native(f"recovery-{name}-001", recovery.config(name))
    assert all(not samples for samples in marks.values()) and len(trace) == 192
    upper = {tag: next(pose(sample) for _, sample in sorted(frames.items())
                       if sample[1][0x0E] == 8 and sample[1][0xB5] == 1 and sample[1][0x1D] == 0
                       and sample[1][0xCE] == 176 and recovery.x(sample[1]) >= 3316)
             for tag, frames in trace.items()}
    assert all(not any(frame > recovery.START and ram[0xCE] == 192 and ram[0x1D] == 0
                       for frame, ram in samples.values()) for samples in trace.values())
    tag = min(trace, key=lambda tag: (-recovery.x(trace[tag][recovery.END][1]), tag))
    summary.update(upper_landing_frames=dict(sorted(Counter(p["frame"] for p in upper.values()).items())),
                   selected=dict(episode=tag, landing=upper[tag], terminal=pose(trace[tag][recovery.END])))
    if name == "fast":
        assert tag == "a1-l-b14475-l1"
        summary["pinned"] = pinned(report, tag, "fceux-upper-return-001", "upper-floor-return.fm2",
                                   trace[tag], recovery.START, recovery.END)
    return summary


def main():
    checked = dict(inputs=drop.references(), catches=catches(),
                   returns={name: returns(name) for name in recovery.SEEDS},
                   vertical_observations={name: return_bound.verify(name) for name in recovery.SEEDS},
                   return_bound=return_bound.bound())
    print(json.dumps(checked, indent=2))


if __name__ == "__main__":
    main()
