#!/usr/bin/env python3
"""Verify the Super Mario Bros. 1-1 exit comparison against saved NES replays."""

from collections import Counter
import csv
import json

from screen import HERE, OUT, ROOT, digest


def rows(path):
    with path.open(newline="") as stream:
        yield from csv.DictReader(stream)


def read(path):
    return json.loads(path.read_text())


def observation(ram):
    return dict(x=256 * ram[0x6D] + ram[0x86] + ram[0x400] / 256, y=ram[0xCE],
                raw_speed=int.from_bytes(ram[0x57:0x58], signed=True),
                force=ram[0x705], state=ram[0x1D])


def beam(style):
    folder = OUT / f"{style}-001"
    report = read(folder / "run.json")
    assert report["status"] == "complete" and report["updates"] == 327_616
    assert report["best_retained_x"] == report["baseline_x"] == 2669.0625
    for filename in ("layers.csv", "paths.csv"):
        assert digest(folder / filename) == report["outputs_sha256"][filename]
    layers = list(rows(folder / "layers.csv"))
    assert [int(r["frame"]) for r in layers] == list(range(1049, 1087))
    assert all(r["baseline_protected"] == "1" for r in layers)
    peak = max(float(row["best_generated_delta"]) for row in layers)
    assert peak == 0.125 and float(layers[-1]["best_generated_delta"]) == 0
    return dict(updates=report["updates"], baseline_x=report["baseline_x"],
                best_retained_x=report["best_retained_x"], peak=peak,
                peak_frames=[int(row["frame"]) for row in layers if float(row["best_generated_delta"]) == peak],
                source=report["source"], trace_sha256=report["outputs_sha256"]["layers.csv"])


def fceux(folder, movie):
    runtime = read(ROOT / "toolchain.json")
    run = read(folder / "validation.json")
    assert run["status"] == "complete" and (folder / "complete.txt").read_text().strip() == "ok"
    assert run["hashes"]["rom"] == runtime["baseline"]["rom_file_sha256"]
    assert run["hashes"]["emulator"] == runtime["fceux"]["binary_sha256"]
    assert run["hashes"]["movie"] == digest(movie)
    assert run["trace_sha256"] == digest(folder / "trace.csv")
    return {int(row["frame"]): row["ram_hex"] for row in rows(folder / "trace.csv")}, run["trace_sha256"]


def lead():
    native = OUT / "short-001"
    movie = HERE / "candidates/early-lead.fm2"
    assert digest(movie) == read(native / "run.json")["candidate_sha256"]["layer_x-1073-1.fm2"]
    expected = next(row for row in rows(native / "paths.csv")
                    if row["kind"] == "layer_x" and row["frame"] == "1073")
    trace, pin = fceux(OUT / "fceux-lead-002", movie)
    actual = observation(bytes.fromhex(trace[1073]))
    for key, native_key in (("x", "x"), ("y", "y"), ("raw_speed", "signed_speed"), ("force", "force"),
                            ("state", "state")):
        assert actual[key] == float(expected[native_key]), key
    return dict(movie=str(movie.relative_to(HERE)), movie_sha256=digest(movie), frame=1073,
                pose=actual, lead=float(expected["x_delta"]), fceux_trace_sha256=pin)


def carry():
    native = OUT / "carry-001"
    report = read(native / "run.json")
    assert report["status"] == "complete"
    assert (report["counters"]["episodes"], report["counters"]["control_replays"]) == (27, 1)
    episode = "y176-s0-f40-surface"
    movie = HERE / "candidates/grounded-phase.fm2"
    assert digest(movie) == report["candidate_sha256"][episode + ".fm2"]
    pinned, pin = fceux(OUT / "fceux-carry-001", movie)
    for filename in ("trace.csv", "milestones.csv"):
        assert digest(native / filename) == report["outputs_sha256"][filename]
    events = list(rows(native / "milestones.csv"))
    splits = Counter(int(row["frame"]) for row in events
                     if row["milestone_id"] == "one-two" and row["episode_id"] != "baseline")
    assert splits == {2507: 12} and not any(row["milestone_id"] == "direct-grab" for row in events)
    checkpoints = {int(row["frame"]): row["ram_hex"] for row in events if row["episode_id"] == episode}
    checkpoints.update({int(row["frame"]): row["ram_hex"] for row in rows(native / "trace.csv")
                        if row["episode_id"] == episode})
    assert len(checkpoints) == 17 and all(pinned[frame] == ram for frame, ram in checkpoints.items())
    return dict(changed_histories=26, changed_playable_splits=splits, direct_grabs=0,
                selected_movie=str(movie.relative_to(HERE)), movie_sha256=digest(movie),
                matched_full_ram_samples=len(checkpoints), fceux_trace_sha256=pin,
                selected_events={row["milestone_id"]: int(row["frame"]) for row in events
                                 if row["episode_id"] == episode})


if __name__ == "__main__":
    print(json.dumps(dict(short=beam("short"), long=beam("long"), early_lead=lead(), carry=carry()), indent=2))
