#!/usr/bin/env python3
"""Rebuild the low-pipe replay evidence from both bounded runs."""

from collections import defaultdict
import json

from low_pipe import HERE, OUT, ROOT, config, digest, references, rows


def load(path):
    return json.loads(path.read_text())


def ram(row):
    return bytes.fromhex(row["ram_hex"])


def pose(state):
    return dict(x=256 * state[0x6D] + state[0x86] + state[0x400] / 256,
                y=state[0xCE], camera=256 * state[0x71A] + state[0x71C],
                engine=state[0x0E], task=state[0x772], destination=[state[0x750], state[0x751]])


def native(name, wait):
    directory = OUT / name
    report_path = directory / "run.json"
    report = load(report_path)
    assert report["status"] == "complete" and report["config"] == config(wait)
    assert report["counters"]["control_replays"] == 1
    trace = defaultdict(dict)
    marks = defaultdict(dict)
    for filename, storage, key in (("trace.csv", trace, "frame"), ("milestones.csv", marks, "milestone_id")):
        path = directory / filename
        assert digest(path) == report["outputs_sha256"][filename]
        for row in rows(path):
            field = int(row[key]) if key == "frame" else row[key]
            storage[row["episode_id"]][field] = (int(row["frame"]), ram(row))
    assert trace["baseline"] == trace["stock-repeat"] and marks["baseline"] == marks["stock-repeat"]
    assert len(trace) == report["counters"]["episodes"]
    changed = set(trace) - {"baseline", "stock-repeat"}
    summary = dict(changed=len(changed), native_frames=report["counters"]["emulated_frames"],
                   waits=wait, manifest_sha256=digest(report_path),
                   intended_room={key: frames["room-two"][0] for key, frames in marks.items() if "room-two" in frames})
    assert summary["intended_room"]["baseline"] == 15917
    return report, summary, marks, trace, changed


def pinned(report, tag, native_trace, reload_frame, reload_ram):
    directory = OUT / "fceux-low-pipe-001"
    path = directory / "trace.csv"
    manifest = load(directory / "validation.json")
    runtime = load(ROOT / "toolchain.json")
    movie = HERE / "candidates/low-pipe-return.fm2"
    assert digest(movie) == manifest["hashes"]["movie"] == report["candidate_sha256"][f"{tag}.fm2"]
    assert manifest["hashes"]["rom"] == runtime["baseline"]["rom_file_sha256"]
    assert manifest["hashes"]["emulator"] == runtime["fceux"]["binary_sha256"]
    assert manifest["status"] == "complete" and digest(path) == manifest["trace_sha256"]
    trace = {int(row["frame"]): ram(row) for row in rows(path)}
    assert list(trace) == list(range(15551, 15923))
    assert all(trace[frame] == state for frame, state in native_trace.values())
    assert trace[reload_frame] == reload_ram
    assert all(state[0x751] != 7 for state in trace.values())
    return dict(movie_sha256=digest(movie), trace_sha256=manifest["trace_sha256"],
                matching_full_ram_frames=len(native_trace) + 1)


def main():
    _, early, early_marks, early_trace, changed = native("run-001", False)
    assert len(changed) == 64 and all("low-pipe" not in early_marks[tag] for tag in changed)
    early["injured_by_15559"] = sum(early_trace[tag][15559][1][0x0E] == 11 for tag in changed)
    seed = early_trace["j15536-h1-neutral"][15563][1]
    assert (seed[0x57], seed[0x705], seed[0x700], seed[0x1D], seed[0x0D] & 128) == (0, 0, 0, 0, 0)
    assert (pose(seed)["x"], pose(seed)["y"]) == (802.0625, 176)

    report, wait, marks, trace, changed = native("wait-001", True)
    pipe = {}
    for tag in changed:
        if "low-pipe" not in marks[tag]:
            continue
        frame, state = marks[tag]["low-pipe"]
        reload_frame, state_after = marks[tag]["room-one-reload"]
        assert reload_frame == frame + 170
        descent = [pose(trace[tag][f][1]) for f in range(frame, frame + 49)]
        assert all(sample["engine"] == 3 and sample["destination"] == [101, 1] for sample in descent)
        pipe[tag] = dict(latch=frame, latch_pose=pose(state), peak_camera=max(p["camera"] for p in descent),
                         reload=reload_frame, reload_pose=pose(state_after))

    assert len(changed) == 105 and len(pipe) == 76
    assert set(wait["intended_room"]) == {"baseline", "stock-repeat"}
    unpaired_reloads = {tag: marks[tag]["room-one-reload"][0] for tag in sorted(changed - pipe.keys())
                        if "room-one-reload" in marks[tag]}
    assert len(unpaired_reloads) == 5 and set(unpaired_reloads.values()) == {15917}
    tag = min(pipe, key=lambda tag: (-pipe[tag]["peak_camera"], pipe[tag]["latch"], tag))
    assert tag == "wait-d0-a16-p2"
    meter = [trace[tag][frame][1][0xCF] for frame in (15611, 15612, 15613)]
    assert meter == [175, 176, 176]
    wait.update(low_pipe_latches=len(pipe), earliest_latch=min(p["latch"] for p in pipe.values()),
                reloads_without_in_window_latch=unpaired_reloads,
                selected=dict(episode=tag, **pipe[tag]), plant_y_near_wait_end=meter)
    wait["pinned"] = pinned(report, tag, trace[tag], *marks[tag]["room-one-reload"])
    print(json.dumps(dict(source=references(), early=early, wait=wait), indent=2))


if __name__ == "__main__":
    main()
