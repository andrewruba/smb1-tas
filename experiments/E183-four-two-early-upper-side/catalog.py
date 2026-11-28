#!/usr/bin/env python3
"""Verify the selected 4-2 replays and compact the upper side comparisons."""

from collections import Counter
import json
from pathlib import Path

from scout import END, FIRST_CONTACT, OUT, ROOT, digest, rows


HERE = Path(__file__).resolve().parent
MOVIES = {
    "running": ("earlier-running-side.fm2", "recovery-running-01-6913-001", "l1-r9-g22-j6952"),
    "walking": ("walking-crest.fm2", "recovery-walking-01-6923-001", "l1-r9-g18-j6952"),
    "deep": ("extended-walking-hold.fm2", "recovery-deep-001", "l1-r9-g18-j6952"),
}
CHECKPOINTS = {
    "running": (6913, 6914, 6918, 6919, 6935, END),
    "walking": (6923, 6924, 6930, 6931, 6947, END),
    "deep": (6924, 6925, 6931, 6932, 6944, 6947, 6948, END),
}


def point(frame, ram):
    x = ram[0x6D] * 256 + ram[0x86]
    camera = ram[0x71A] * 256 + ram[0x71C]
    return dict(frame=frame, x=x + ram[0x400] / 256, camera=camera, separation=x - camera, y=ram[0xCE],
                raw_speed=ram[0x57], vertical_speed=ram[0x9F] if ram[0x9F] < 128 else ram[0x9F] - 256,
                fall_force=ram[0x70A], side_timer=ram[0x785], side_mask=ram[0x490])


def measured_run(folder):
    path = folder / "run.json"
    run = json.loads(path.read_text())
    assert run["status"] == "complete" and run["counters"]["control_replays"] == 1
    milestones = folder / "milestones.csv"
    assert digest(milestones) == run["outputs_sha256"][milestones.name]
    events = [row for row in rows(milestones) if row["episode_id"] != "baseline"]
    evidence = dict(run=folder.name, manifest_sha256=digest(path), trace_sha256=run["outputs_sha256"]["trace.csv"],
                    source=run["source"], counters=run["counters"], events=dict(Counter(r["milestone_id"] for r in events)))
    return run, events, evidence


def native_trace(folder, run, episode):
    path = folder / "trace.csv"
    assert digest(path) == run["outputs_sha256"][path.name]
    return {int(row["frame"]): bytes.fromhex(row["ram_hex"]) for row in rows(path) if row["episode_id"] == episode}


def check_replay(name, runs, scouts, toolchain):
    filename, batch, episode = MOVIES[name]
    run = runs[batch]
    movie = HERE / "candidates" / filename
    folder = OUT / f"fceux-{name}-001"
    validation = folder / "validation.json"
    playback = json.loads(validation.read_text())
    trace = folder / "trace.csv"
    assert playback["status"] == "complete" and digest(trace) == playback["trace_sha256"]
    assert playback["hashes"]["movie"] == digest(movie) == run["candidate_sha256"][episode + ".fm2"]
    assert playback["hashes"]["emulator"] == toolchain["fceux"]["binary_sha256"]
    assert playback["hashes"]["rom"] == toolchain["baseline"]["rom_file_sha256"]
    source = Path(run["movie"])
    scout = source.parents[1]
    prefix = native_trace(scout, scouts[scout.name], source.stem)
    continuation = native_trace(OUT / batch, run, episode)
    branch = run["config"]["branch_frame"]
    assert prefix[branch] == continuation[branch]
    expected = {frame: ram for frame, ram in prefix.items() if frame < branch} | continuation
    actual = {int(row["frame"]): bytes.fromhex(row["ram_hex"]) for row in rows(trace)}
    assert list(actual) == list(range(FIRST_CONTACT, END + 1)) and actual == expected
    return dict(movie=f"candidates/{filename}", movie_sha256=digest(movie), episode=episode,
                validation_sha256=digest(validation), trace_sha256=digest(trace),
                matching_full_ram_frames=len(actual), checkpoints=[point(frame, actual[frame]) for frame in CHECKPOINTS[name]])


def collect():
    scouts, scouting = {}, []
    for name in ("running", "walking"):
        directory = OUT / f"{name}-001"
        run, _, evidence = measured_run(directory)
        scouts[directory.name] = run
        scouting.append(evidence)
    assert [item["events"]["live-end"] for item in scouting] == [324, 330]
    runs, recoveries, samples = {}, [], {}
    for folder in sorted(OUT.glob("recovery-*-001")):
        run, observations, summary = measured_run(folder)
        assert run["counters"]["episodes"] == 181
        runs[folder.name] = run
        recoveries.append(summary)
        for row in observations:
            samples.setdefault(row["milestone_id"], []).append(point(int(row["frame"]), bytes.fromhex(row["ram_hex"])))

    held, finish = samples["last-hold"], samples["live-end"]
    assert len(runs) == 7 and len(finish) == 1260
    position = [sample for sample in finish if sample["x"] >= 911.625]
    separation = [sample for sample in finish if sample["separation"] >= 132]
    joint = [sample for sample in position if sample["separation"] >= 132]
    toolchain = json.loads((ROOT / "toolchain.json").read_text())
    return dict(scouts=scouting, recovery_runs=recoveries, changed_recoveries=len(finish),
                east_side_responses=len(samples.get("upper-east-side", [])),
                best_hold=max(held, key=lambda sample: sample["x"] - sample["camera"]),
                best_x=max(finish, key=lambda sample: sample["x"]),
                best_x_with_required_separation=max(separation, key=lambda sample: sample["x"]),
                best_separation=max(finish, key=lambda sample: sample["x"] - sample["camera"]),
                position_qualified=len(position), separation_qualified=len(separation), jointly_qualified=len(joint),
                replays={name: check_replay(name, runs, scouts, toolchain) for name in MOVIES})


if __name__ == "__main__":
    print(json.dumps(collect(), indent=2))
