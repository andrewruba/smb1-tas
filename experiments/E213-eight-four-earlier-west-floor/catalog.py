#!/usr/bin/env python3
"""Verify the saved NES 8-4 floor scouts and bounded return calculation."""

from collections import Counter
import json

from scout import OUT, ROOT, digest, inspect, native_file, played_pose, read_rows


HERE = ROOT / "experiments/E213-eight-four-earlier-west-floor"
DEFINITION = "50b5ee8705bbb1e6d43abfb1f7b2c1766c9e806a"
WITNESSES = {
    "west-floor": ("west", "a1-j16406-a14", "west-projected", (16395, 16445)),
    "early-selection": ("east", "r1-j16461-a15-f1-c1-b16500", "east-early", (16503,)),
    "early-loaded-return": ("east", "r1-j16461-a15-f1-c1-b16494", "east-recovery", (16508, 16512, 16518)),
}


def verify(name, source):
    family, episode, lane, checkpoints = source
    tracked = HERE / "candidates" / f"{name}.fm2"
    native = OUT / f"{family}-001"
    assert digest(tracked) == digest(native / "candidates" / f"{episode}.fm2")
    report = json.loads((native / "run.json").read_text())
    assert report["source"] == {"commit": DEFINITION, "dirty": False}
    assert report["candidate_sha256"][f"{episode}.fm2"] == digest(tracked)
    folder = OUT / f"{lane}-fceux-001"
    metadata = folder / "validation.json"
    trace = folder / "trace.csv"
    pinned = json.loads(metadata.read_text())
    tools = json.loads((ROOT / "toolchain.json").read_text())
    assert pinned["status"] == "complete" and pinned["trace_sha256"] == digest(trace)
    assert pinned["hashes"]["movie"] == digest(tracked)
    assert pinned["hashes"]["emulator"] == tools["fceux"]["binary_sha256"]
    assert pinned["hashes"]["rom"] == tools["baseline"]["rom_file_sha256"]
    archive = {int(row["frame"]): row["ram_hex"] for row in read_rows(native_file(family, "trace.csv"))
               if row["episode_id"] == episode}
    replay = {int(row["frame"]): row["ram_hex"] for row in read_rows(trace)}
    common = archive.keys() & replay.keys()
    assert all(archive[frame] == replay[frame] for frame in common)
    return dict(movie_sha256=digest(tracked), pinned_sha256=digest(metadata), trace_sha256=digest(trace),
                full_ram_matches=len(common), checkpoints=[played_pose(name, frame, bytes.fromhex(replay[frame]))
                                                          for frame in checkpoints])


def main():
    west = list(read_rows(native_file("west", "milestones.csv")))
    high = {row["episode_id"] for row in west if row["milestone_id"] == "high-pipe"}
    west_leads = [row for row in west if row["milestone_id"] == "west-floor" and row["episode_id"] not in high
                  and int(row["frame"]) < 16449 and row["speed"] == "40"]
    assert len(west_leads) == 63 and sum(row["frame"] == "16445" for row in west_leads) == 18
    east = list(read_rows(native_file("east", "milestones.csv")))
    selections = [row for row in east if row["milestone_id"] == "water" and row["episode_id"] != "baseline"]
    grounded = Counter(row["frame"] for row in selections if bytes.fromhex(row["ram_hex"])[0x1D] == 0)
    assert len(selections) == 684 and grounded["16503"] == 216
    assert sum(int(row["episode_id"].split("-j")[1][:5]) < 16450 for row in selections) == 576
    results = inspect()
    assert results["earliest_running_floor"]["frame"] == 16501
    assert results["best_loaded_floor"]["frame"] == 16508
    anchors = {name: verify(name, source) for name, source in WITNESSES.items()}
    assert [record["full_ram_matches"] for record in anchors.values()] == [33, 39, 39]

    screen_path = OUT / "return-screen.json"
    screen = json.loads(screen_path.read_text())
    assert screen["status"] == "complete" and screen["model_updates"] == 1_047_776
    assert screen["checked_movements"] == 25 and len(screen["roots"]) == 14
    picks = [option for options in screen["leaders"].values() for option in options]
    best = min(option["relaxed_deadline_ticks"] for option in picks)
    assert len(picks) == 4 and best / 16 == 3409.75
    native_runs = {name: digest(OUT / f"{name}-001/run.json") for name in ("west", "east")}
    print(json.dumps(dict(definition=DEFINITION, native_runs=native_runs,
                          west_qualifying=63, earliest_west_qualifying=18, east_water_selections=684,
                          east_earliest_grounded_water_selections=216, observed=results, pinned=anchors,
                          return_model_sha256=digest(screen_path), return_model_updates=screen["model_updates"],
                          return_best_x=best / 16, return_missing_pixels=(best - 3404 * 16 - 15) / 16), indent=2))


if __name__ == "__main__":
    main()
