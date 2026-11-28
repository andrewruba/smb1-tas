#!/usr/bin/env python3
"""Rebuild the transferred water-pipe route and calibrated result."""

from collections import defaultdict
import json

from transfer import HERE, OUT, ROOT, START, capture, config, digest, load, references, sample
from observe import rows
from catalog import world_x


def native():
    directory = OUT / "run-001"
    manifest = directory / "run.json"
    receipt = load(manifest)
    assert receipt["status"] == "complete" and receipt["config"] == config(references())
    assert receipt["counters"]["episodes"] == 22 and receipt["counters"]["control_replays"] == 1
    trace, events = defaultdict(dict), defaultdict(dict)
    for name, key, output in (("trace.csv", "frame", trace), ("milestones.csv", "milestone_id", events)):
        path = directory / name
        assert receipt["outputs_sha256"][name] == digest(path)
        for row in rows(path):
            f = int(row["frame"])
            output[row["episode_id"]][f if key == "frame" else row[key]] = f, bytes.fromhex(row["ram_hex"])
    assert trace["baseline"] == trace["stock-repeat"] and events["baseline"] == events["stock-repeat"]
    assert {key: value[0] for key, value in events["baseline"].items()} == {
        "water-selection": 16515, "entry": 16549, "playable-water": 16719}
    changed = set(trace) - {"baseline", "stock-repeat"}
    assert len(changed) == 20
    summary = {}
    for tag in sorted(changed):
        observations = {key: value[0] for key, value in events[tag].items()}
        x = trace[tag][16548][1]
        record = dict(events=observations, deadline_x=world_x(x), deadline_y=x[0xCE])
        contacts = [sample(f, ram) for f, ram in trace[tag].values() if 16530 <= f <= 16548 and not ram[0x490] & 2]
        if contacts:
            record["first_return_side_contact"] = contacts[0]
        summary[tag] = record
    assert sum(details["events"].get("water-selection") == 16514 for details in summary.values()) == 10
    assert {tag for tag, details in summary.items() if "playable-water" in details["events"]} == {
        "mrwint-full", "mrwint-early-down"}
    assert all(details["events"].get("playable-water", 16719) == 16719 for details in summary.values())
    return receipt, dict(manifest_sha256=digest(manifest), histories=summary), trace, events


def timing(movie, runtime):
    directory = OUT / "finish-001"
    measurement = load(directory / "measurement.json")
    path = directory / "trace.csv"
    assert measurement["status"] == "complete" and measurement["full_completion"]
    assert measurement["settings"] == {"PAL": 0, "NewPPU": 0}
    assert measurement["trace_sha256"] == digest(path)
    for key, checksum in dict(movie=digest(movie), rom=runtime["baseline"]["rom_file_sha256"],
                              emulator=runtime["fceux"]["binary_sha256"],
                              worker=digest(ROOT / "scripts/measure_timing.lua")).items():
        assert measurement["hashes"][key] == checksum
    assert measurement["events"] == {"lua_start": 0, "axe_handler": 17867,
                                    "victory_transition": 17867, "late_ending": 18757}
    assert measurement["underwater_ready_frame"] == 16719
    assert measurement["published_convention_frame"] == 17868
    sprite_frames = (17867, 17868, 17869)
    sprites = {int(row["frame"]): int(row["oam_visible"]) for row in rows(path)
               if int(row["frame"]) in sprite_frames}
    calibration = ROOT / "local/experiments/E001/calibration-001/baseline-a"
    baseline = load(calibration / "measurement.json")
    assert baseline["hashes"]["movie"] == runtime["baseline"]["movie_sha256"]
    assert baseline["published_convention_frame"] == 17868
    screenshots = {f: digest(directory / f"frame-{f}.png") for f in sprite_frames}
    assert screenshots == {f: digest(calibration / f"frame-{f}.png") for f in sprite_frames}
    return dict(displayed_axe=17868, events=measurement["events"], visible_sprite_slots=sprites,
                trace_sha256=digest(path), screenshots=screenshots, screenshots_match_calibration=True)


def main():
    native_report, screen, trace, events = native()
    movie = HERE / "candidates/published-turn.fm2"
    tag = "mrwint-full"
    assert digest(movie) == native_report["candidate_sha256"][f"{tag}.fm2"]
    runtime = load(ROOT / "toolchain.json")
    receipt, pinned = capture(OUT / "fceux-published-turn-001", digest(movie), runtime)
    expected = {f: ram for f, ram in (*trace[tag].values(), *events[tag].values())}
    assert all(pinned[frame] == ram for frame, ram in expected.items())
    assert len(expected) == 197
    root = sample(START + 138, pinned[START + 138])
    assert (root["x"], root["raw_speed"]) == (3430.75, 40)
    cap_steps = [min(40, 10 + 2 * remaining) for remaining in range(15, -1, -1)]
    assert sum(cap_steps) == 400
    deadline = sample(16548, pinned[16548])
    assert (deadline["x"], deadline["y"], deadline["status"]) == (3406.4375, 80, 0)
    comparison = dict(movie_sha256=digest(movie), trace_sha256=receipt["trace_sha256"],
                      ram_samples_matched=len(expected), deadline=deadline, startup_turn_root=root,
                      shifted_turn_upper_x=root["x"] + sum(cap_steps) / 16)
    print(json.dumps(dict(native=screen, pinned=comparison, timing=timing(movie, runtime)), indent=2))


if __name__ == "__main__":
    main()
