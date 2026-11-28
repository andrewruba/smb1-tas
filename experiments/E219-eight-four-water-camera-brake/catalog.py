#!/usr/bin/env python3
"""Reproduce the compact E219 facts from the two valid native runs and FCEUX."""

from collections import Counter
import json

from route import CAP_DIRECTORY, OUT, ROOT, camera_x, digest, ram_state, read_rows, x_ticks


HERE = ROOT / "experiments/E219-eight-four-water-camera-brake"
DEFINITION = "f343bb27af7518b030c4fbdf155a067478cc16f9"
CORRECTION = "f217ae4ee655758394d4a49ba2826bd3d0fea65d"
EARLY = "s04-neutral-both"
CAP_RETURN = "s14-both-left"
RETURN = "j16533-p1-a10-c0-d1"


def read_json(path):
    return json.loads(path.read_text())


def native(name, episodes, advances):
    folder = OUT / name
    report = folder / "run.json"
    data = read_json(report)
    assert data["status"] == "complete" and data["source"] == {"commit": CORRECTION, "dirty": False}
    assert (data["counters"]["episodes"], data["counters"]["emulated_frames"],
            data["counters"]["control_replays"]) == (episodes, advances, 1)
    for filename in ("trace.csv", "episodes.csv", "milestones.csv"):
        assert data["outputs_sha256"][filename] == digest(folder / filename)
    return folder, digest(report)


def frame_map(folder, history=None):
    return {int(row["frame"]): bytes.fromhex(row["ram_hex"])
            for row in read_rows(folder / "trace.csv")
            if history is None or row["episode_id"] == history}


def pose(ram):
    speed, force, cached, facing, *_ = ram_state(ram)
    return dict(x=x_ticks(ram) / 16, y=ram[0xce], movement_state=ram[0x1d],
                speed=speed, force=force, cached_speed=cached, facing=facing,
                camera=camera_x(ram), parser_task=ram[0x71f], scroll_accumulator=ram[0x73d],
                screen_right=256 * ram[0x71b] + ram[0x71d], enemy_row_offset=ram[0x739],
                destination=[ram[0x750], ram[0x751]])


def pinned(name, tracked_name, native_folder, history, checkpoints, comparisons):
    folder = OUT / name
    traced = frame_map(folder)
    report = folder / "validation.json"
    data = read_json(report)
    tools = read_json(ROOT / "toolchain.json")
    movie = digest(HERE / "candidates" / f"{tracked_name}.fm2")
    assert movie == digest(native_folder / "candidates" / f"{history}.fm2") == data["hashes"]["movie"]
    assert data["hashes"]["rom"] == tools["baseline"]["rom_file_sha256"]
    assert data["hashes"]["emulator"] == tools["fceux"]["binary_sha256"]
    assert data["status"] == "complete" and data["trace_sha256"] == digest(folder / "trace.csv")
    assert list(traced) == list(range(data["start_frame"], data["end_frame"] + 1))
    matched = 0
    for source, identifier in comparisons:
        observed = frame_map(source, identifier)
        shared = traced.keys() & observed.keys()
        assert all(traced[frame] == observed[frame] for frame in shared)
        matched += len(shared)
    for ram in traced.values():
        assert (ram[0x74e], ram[0x0e], ram[0x750], ram[0x751]) not in ((3, 3, 2, 0), (0, 8, 2, 0))
    return dict(movie_sha256=movie, verification_sha256=digest(report), trace_sha256=data["trace_sha256"],
                full_ram_matches=matched, last_frame=data["end_frame"],
                samples={frame: pose(traced[frame]) for frame in checkpoints})


def main():
    discarded_path = OUT / "cap-001/run.json"
    discarded = read_json(discarded_path)
    assert discarded["source"]["commit"] == DEFINITION
    assert discarded["counters"]["episodes"] == 171
    cap, cap_sha = native(CAP_DIRECTORY, 171, 40_287)
    returned, return_sha = native("return-001", 97, 50_091)
    selections = Counter((int(row["frame"]), int(row["speed"]))
                         for row in read_rows(cap / "milestones.csv")
                         if row["episode_id"] != "baseline" and row["milestone_id"] == "water-floor")
    assert sum(selections.values()) == 170
    assert selections[16503, 24] == 68 and selections[16504, 20] == 5
    baseline = [(row["episode_id"], row["milestone_id"], int(row["frame"]))
                for row in read_rows(returned / "milestones.csv")]
    assert baseline == [("baseline", "water-pipe", 16549), ("baseline", "playable-water", 16719)]
    possible = []
    for row in read_rows(returned / "trace.csv"):
        if row["episode_id"] == "baseline" or row["frame"] != "16548":
            continue
        ram = bytes.fromhex(row["ram_hex"])
        assert (ram[0x750], ram[0x751], ram[0x0e]) == (2, 0, 8)
        possible.append(x_ticks(ram))
    assert len(possible) == 96 and min(possible) == 54811
    path = OUT / "screen.json"
    report = read_json(path)
    assert report["status"] == "complete" and report["fallback"]
    assert (report["checked_movements"], report["model_updates"], len(report["roots"])) == (510, 2501216, 272)
    assert len(report["leaders"]["16533"]) == 4

    early = pinned("fceux-early-001", "early-slow-selection", cap, EARLY, (16501, 16502, 16503), ((cap, EARLY),))
    best = pinned("fceux-return-001", "closest-return", returned, RETURN,
                  (16503, 16504, 16512, 16518, 16532, 16533, 16548, 16551),
                  ((cap, CAP_RETURN), (returned, RETURN)))
    assert (early["full_ram_matches"], best["full_ram_matches"]) == (18, 45)
    s = early["samples"][16503]
    assert (s["x"], s["speed"], s["force"], s["camera"], s["destination"]) == (3457.0625, 24, 12, 3345, [2, 0])
    s = best["samples"][16548]
    assert (s["x"], s["y"], s["speed"], s["movement_state"]) == (3425.6875, 81, -24, 1)
    print(json.dumps(dict(definition=DEFINITION, correction=CORRECTION,
                          discarded=dict(run_sha256=digest(discarded_path),
                                         reason="FM2 controller mask order changed the archived prefix"),
                          cap_run_sha256=cap_sha, return_run_sha256=return_sha,
                          screen_sha256=digest(path), screen_updates=report["model_updates"],
                          screen_observed_starts=len(report["roots"]), return_histories=len(possible),
                          changed_latches=0, changed_playable_water=0,
                          baseline_latch_frame=16549, baseline_playable_water_frame=16719,
                          return_short_pixels=s["x"] - 3404.9375,
                          first_selection=[dict(frame=f, speed=v, histories=n)
                                           for (f, v), n in sorted(selections.items())],
                          pinned=dict(early_selection=early, best_return=best)), indent=2))


if __name__ == "__main__":
    main()
