#!/usr/bin/env python3
"""Check the local NES scout, contact, and original-start playback archives."""

import argparse
from collections import Counter
import csv
import json
from pathlib import Path

from scout import ROOT, OUT, contact_seeds, digest, events, scout_batches, timing_seeds


HERE = Path(__file__).resolve().parent


def archive(batch):
    config = OUT / f"{batch}.json"
    report = OUT / f"{batch}-001/run.json"
    run = json.loads(report.read_text())
    assert run["status"] == "complete" and run["counters"]["control_replays"] == 1
    assert run["hashes_sha256"]["config"] == digest(config)
    assert run["counters"]["emulated_frames"] == run["bounds"]["max_emulated_frames"]
    trials = json.loads(config.read_text())["trials"]
    assert len(trials) + 1 == run["counters"]["episodes"]
    changed = {trial["id"] for trial in trials if trial["edits"]}
    milestones = list(events(batch))
    counts = Counter(label for label, _, _, movie, _ in milestones if movie.stem in changed)
    record = {"report_sha256": digest(report), "config_sha256": digest(config),
              "milestones_sha256": run["outputs_sha256"]["milestones.csv"], "source": run["source"],
              "changed_histories": len(changed), "explicit_comparisons": len(trials) - len(changed),
              "native_advances": run["counters"]["emulated_frames"], "milestones": dict(sorted(counts.items()))}
    return record, [(frame, ram[0xce], ram[0x45], ram[0x400]) for label, frame, ram, movie, _ in milestones
                    if label == "direct-flag" and movie.stem in changed]


def pinned(name, batch, trial, replay, runtime):
    movie = HERE / "candidates" / f"{name}.fm2"
    folder = OUT / replay
    trace = folder / "trace.csv"
    report = json.loads((folder / "validation.json").read_text())
    assert report["status"] == "complete" and report["trace_sha256"] == digest(trace)
    assert report["hashes"]["movie"] == digest(movie)
    assert report["hashes"]["emulator"] == runtime["fceux"]["binary_sha256"]
    assert report["hashes"]["rom"] == runtime["baseline"]["rom_file_sha256"]
    with trace.open(newline="") as stream:
        pinned_ram = {int(row["frame"]): bytes.fromhex(row["ram_hex"]) for row in csv.DictReader(stream)}
    comparisons = []
    for label, frame, ram, exported, checksum in events(batch):
        if exported.stem == trial:
            assert frame in pinned_ram and len(ram) == 2048 and pinned_ram[frame] == ram
            assert digest(exported) == checksum == digest(movie)
            comparisons.append({"milestone": label, "frame": frame, "state": state(ram)})
    assert comparisons
    return {"movie_sha256": digest(movie), "trace_sha256": digest(trace),
            "verification_sha256": digest(folder / "validation.json"), "comparisons": comparisons}, pinned_ram


def state(ram):
    return {"x": ram[0x6d] * 256 + ram[0x86] + ram[0x400] / 256, "y": ram[0xce],
            "speed": int.from_bytes(ram[0x57:0x58], "little", signed=True), "vertical_fraction": ram[0x416],
            "moving": ram[0x45], "star_task": ram[0x746], "six_tick_timer": ram[0x796]}


def full_tie(replay, movie_sha256, runtime):
    folder = OUT / replay
    trace = folder / "trace.csv"
    report = json.loads((folder / "measurement.json").read_text())
    assert report["status"] == "complete" and report["trace_sha256"] == digest(trace)
    assert report["hashes"]["movie"] == movie_sha256 and report["full_completion"]
    assert report["hashes"]["emulator"] == runtime["fceux"]["binary_sha256"]
    assert report["hashes"]["rom"] == runtime["baseline"]["rom_file_sha256"]
    ready = {"world": "0", "level": "1", "mode": "1", "task": "3", "engine": "8", "area_type": "2",
             "area_pointer": "192", "entrance_page": "0", "x_page": "0"}
    with trace.open(newline="") as stream:
        one_two = next(int(row["frame"]) for row in csv.DictReader(stream)
                       if all(row[key] == value for key, value in ready.items()))
    assert one_two == 2486 and report["published_convention_frame"] == 17868
    baseline = ROOT / "local/experiments/E001/calibration-001/baseline-a"
    image_matches = {}
    for frame in (17867, 17868, 17869):
        name = f"frame-{frame}.png"
        assert digest(folder / name) == digest(baseline / name)
        image_matches[str(frame)] = digest(folder / name)
    return {"measurement_sha256": digest(folder / "measurement.json"), "trace_sha256": digest(trace),
            "movie_sha256": movie_sha256, "playable_one_two": one_two, "displayed_axe": 17868,
            "internal_axe": report["events"]["axe_handler"], "ending": report["events"]["late_ending"],
            "baseline_image_matches": image_matches}


def catalog():
    runtime = json.loads((ROOT / "toolchain.json").read_text())
    seeds = contact_seeds()
    assert len(seeds) == 6
    batches = [*scout_batches(), *(f"contact-{index:02d}" for index in range(1, len(seeds) + 1))]
    archives, direct = {}, Counter()
    for batch in batches:
        archives[batch], flags = archive(batch)
        direct.update(flags)
    assert sum(direct.values()) == 64 and all(frame == 1288 and y == 164 for frame, y, _, _ in direct)
    assert direct[1288, 164, 1, 112] == 8 and not timing_seeds(batches)
    early, _ = pinned("early-stair-floor", "scout-lead", "j1202h7-j1227h1", "fceux-early-floor-001", runtime)
    forward, walk = pinned("forward-grab-tie", "contact-06", "jump-079", "fceux-best-contact-001", runtime)
    forward["castle_and_timer"] = {str(frame): state(walk[frame]) for frame in (1413, 1414, 1816, 1817)}
    assert walk[1414][0x746] == 2 and walk[1817][0x746] == 4 and walk[1817][0x796] == 6
    return {"batches": archives, "contact_parents": [str(path.relative_to(ROOT)) for path in seeds],
            "direct_grab_classes": [{"frame": frame, "y": y, "moving": moving,
                                     "x_fraction": fraction / 256, "histories": count}
                                    for (frame, y, moving, fraction), count in sorted(direct.items())],
            "qualifying_timing_histories": 0, "early_stair_floor": early, "forward_grab": forward,
            "verified_full_ties": {
                "forward_grab": full_tie("fceux-best-tie-001", forward["movie_sha256"], runtime),
                "scout_stock": full_tie("fceux-tie-001", digest(OUT / "scout-stock-001/candidates/j1202h7-j1230h3.fm2"), runtime)}}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    path = HERE / "evidence.json"
    payload = json.dumps(catalog(), indent=2) + "\n"
    if args.write:
        path.write_text(payload)
    else:
        assert path.read_text() == payload
    print("E164 evidence verified.")


if __name__ == "__main__":
    main()
