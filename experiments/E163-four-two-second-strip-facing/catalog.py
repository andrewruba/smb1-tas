#!/usr/bin/env python3
"""Check the NES 4-2 controller replays and summarize their setup distance."""

from collections import Counter
import json
from pathlib import Path

from scout import OUT, RECOVER_END, ROOT, digest, read_rows


HERE = Path(__file__).resolve().parent
WITNESSES = {
    "hold": ("both-facing-hold.fm2", "recovery-p6925-c2-a17-6950-001", "l1-p0-r10"),
    "restart": ("earlier-restart.fm2", "recovery-p6926-c0-a17-6949-001", "l1-p0-r8"),
}


def signed(value):
    byte = int(value)
    return byte if byte < 128 else byte - 256


def point(row):
    ram = bytes.fromhex(row["ram_hex"])
    integer_x = ram[0x6D] * 256 + ram[0x86]
    camera = ram[0x71A] * 256 + ram[0x71C]
    return dict(frame=int(row["frame"]), x=integer_x + ram[0x400] / 256, y=ram[0xCE], camera=camera,
                separation=integer_x - camera, speed=signed(ram[0x57]), facing=ram[0x33], force=ram[0x705],
                side_timer=ram[0x785])


def checked_run(folder):
    manifest = folder / "run.json"
    report = json.loads(manifest.read_text())
    assert report["status"] == "complete" and report["counters"]["control_replays"] == 1
    path = folder / "milestones.csv"
    assert digest(path) == report["outputs_sha256"][path.name]
    rows = [row for row in read_rows(path) if row["episode_id"] != "baseline"]
    return report, rows, dict(run=folder.name, source=report["source"], manifest_sha256=digest(manifest),
                              milestones_sha256=digest(path), counters=report["counters"],
                              events=dict(Counter(row["milestone_id"] for row in rows)))


def check_replay(name, toolchain, runs):
    filename, batch, episode = WITNESSES[name]
    movie = HERE / "candidates" / filename
    measured = OUT / f"fceux-{name}-001"
    validation = measured / "validation.json"
    report = json.loads(validation.read_text())
    trace = measured / "trace.csv"
    assert report["status"] == "complete" and report["trace_sha256"] == digest(trace)
    assert report["hashes"]["movie"] == digest(movie) == runs[batch]["candidate_sha256"][episode + ".fm2"]
    assert report["hashes"]["emulator"] == toolchain["fceux"]["binary_sha256"]
    assert report["hashes"]["rom"] == toolchain["baseline"]["rom_file_sha256"]
    native = OUT / batch / "trace.csv"
    assert digest(native) == runs[batch]["outputs_sha256"][native.name]
    sampled = {int(row["frame"]): row for row in read_rows(native) if row["episode_id"] == episode}
    pinned = {int(row["frame"]): row["ram_hex"] for row in read_rows(trace)}
    assert list(pinned) == list(range(report["start_frame"], RECOVER_END + 1))
    assert pinned == {frame: row["ram_hex"] for frame, row in sampled.items()}
    positions = [point(row) for row in sampled.values()]
    return dict(movie=f"candidates/{filename}", movie_sha256=digest(movie), batch=batch, episode=episode,
                pinned_validation_sha256=digest(validation), pinned_trace_sha256=digest(trace),
                matching_full_ram_frames=len(pinned), first=positions[0],
                last_hold=next(point for point in positions if point["side_timer"] == 1), end=positions[-1])


def collect():
    _, _, scout = checked_run(OUT / "scout-001")
    assert scout["counters"]["episodes"] == 721
    runs, recoveries, rows = {}, [], []
    for folder in sorted(OUT.glob("recovery-*-001")):
        report, events, evidence = checked_run(folder)
        assert report["counters"]["episodes"] == 61
        runs[folder.name] = report
        recoveries.append(evidence)
        rows.extend(events)
    assert len(runs) == 10
    held = [point(row) for row in rows if row["milestone_id"] == "last-hold"]
    live = [point(row) for row in rows if row["milestone_id"] == "live-end"]
    floor = [point(row) for row in rows if row["milestone_id"] == "lower-ground"]
    ceiling = max((sample["x"] + sum(min(40, sample["speed"] + 2 * offset)
                                      for offset in range(1, RECOVER_END - sample["frame"] + 1)) / 16, index)
                  for index, sample in enumerate(floor))
    assert max(held, key=lambda item: item["x"] - item["camera"])["x"] == 876.375
    assert max(live, key=lambda item: item["x"])["x"] == 894.5625
    assert ceiling[0] == 899.0625
    toolchain = json.loads((ROOT / "toolchain.json").read_text())
    return dict(scout=scout, recovery_runs=recoveries, changed_recovery_histories=len(live),
                held_separation_132=sum(row["separation"] >= 132 for row in held),
                ordinary_6982_x_required=911.625, best_6982_x=max(row["x"] for row in live),
                projected_ceiling=dict(floor_starts=len(floor), x=ceiling[0], from_state=floor[ceiling[1]]),
                replays={name: check_replay(name, toolchain, runs) for name in WITNESSES})


if __name__ == "__main__":
    print(json.dumps(collect(), indent=2))
