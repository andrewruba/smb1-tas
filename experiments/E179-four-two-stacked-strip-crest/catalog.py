#!/usr/bin/env python3
"""Verify selected 4-2 input replays and compact the stacked-row observations."""

from collections import Counter
import json
from pathlib import Path

from scout import END, FIRST_CONTACT, OUT, ROOT, digest, rows


HERE = Path(__file__).resolve().parent
MOVIES = {
    "west": ("west-camera-stop.fm2", "recovery-01-6914-j6898-a11-p0-t1-c0-001", "l1-r9-p0-g0-j6944"),
    "deep": ("deeper-foot-contact.fm2", "recovery-03-6913-j6899-a8-p1-t1-c0-001", "l1-r7-p0-g18-j6944"),
}


def point(frame, ram):
    x = ram[0x6D] * 256 + ram[0x86]
    camera = ram[0x71A] * 256 + ram[0x71C]
    speed = ram[0x57]
    return dict(frame=frame, x=x + ram[0x400] / 256, camera=camera, separation=x - camera, y=ram[0xCE],
                raw_speed=speed if speed < 128 else speed - 256, side_timer=ram[0x785], side_mask=ram[0x490],
                moving=ram[0x45], vertical_speed=ram[0x9F])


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


def check_replay(name, runs, scout, toolchain):
    filename, batch, episode = MOVIES[name]
    run = runs[batch]
    movie = HERE / "candidates" / filename
    folder = OUT / f"fceux-{name}-001"
    validation = folder / "validation.json"
    replay = json.loads(validation.read_text())
    trace = folder / "trace.csv"
    assert replay["status"] == "complete" and digest(trace) == replay["trace_sha256"]
    assert replay["hashes"]["movie"] == digest(movie) == run["candidate_sha256"][episode + ".fm2"]
    assert replay["hashes"]["emulator"] == toolchain["fceux"]["binary_sha256"]
    assert replay["hashes"]["rom"] == toolchain["baseline"]["rom_file_sha256"]
    prefix = native_trace(OUT / "scout-001", scout, Path(run["movie"]).stem)
    continuation = native_trace(OUT / batch, run, episode)
    branch = run["config"]["branch_frame"]
    assert prefix[branch] == continuation[branch]
    expected = {frame: ram for frame, ram in prefix.items() if frame < branch} | continuation
    actual = {int(row["frame"]): bytes.fromhex(row["ram_hex"]) for row in rows(trace)}
    assert list(actual) == list(range(FIRST_CONTACT, END + 1)) and actual == expected
    checkpoints = (6914, 6915, 6920, 6921, 6922, 6937, END) if name == "west" else (6913, 6914, 6915, 6916, 6934, END)
    return dict(movie=f"candidates/{filename}", movie_sha256=digest(movie), episode=episode,
                validation_sha256=digest(validation), trace_sha256=digest(trace),
                matching_full_ram_frames=len(actual), checkpoints=[point(frame, actual[frame]) for frame in checkpoints])


def collect():
    scout, _, scouting = measured_run(OUT / "scout-001")
    assert scouting["events"] == {"upper-contact": 40, "upper-support": 252, "live-end": 770}
    runs, recoveries, held, finish = {}, [], [], []
    for folder in sorted(OUT.glob("recovery-*-001")):
        run, observations, summary = measured_run(folder)
        assert run["counters"]["episodes"] == 193 and summary["events"]["lower-row"] == 192
        runs[folder.name] = run
        recoveries.append(summary)
        for row in observations:
            sample = point(int(row["frame"]), bytes.fromhex(row["ram_hex"]))
            if row["milestone_id"] == "last-hold":
                held.append(sample)
            elif row["milestone_id"] == "live-end":
                finish.append(sample)

    assert len(runs) == 4 and len(finish) == 768
    position = [sample for sample in finish if sample["x"] >= 911.625]
    separation = [sample for sample in finish if sample["separation"] >= 132]
    joint = [sample for sample in position if sample["separation"] >= 132]
    toolchain = json.loads((ROOT / "toolchain.json").read_text())
    return dict(scout=scouting, recoveries=recoveries, changed_recoveries=len(finish),
                best_last_hold=max(held, key=lambda sample: sample["x"] - sample["camera"]),
                position_qualified=len(position), separation_qualified=len(separation), jointly_qualified=len(joint),
                best_x_at_required_separation=max(separation, key=lambda sample: sample["x"]),
                fastest=max(finish, key=lambda sample: sample["x"]),
                replays={name: check_replay(name, runs, scout, toolchain) for name in MOVIES})


if __name__ == "__main__":
    print(json.dumps(collect(), indent=2))
