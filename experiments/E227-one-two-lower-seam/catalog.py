#!/usr/bin/env python3
"""Reconcile the lower-roof witness and the correct-pipe comparisons."""

import csv
import json

from seam import HERE, OUT, ROOF, ROOT, check_pins, eligible_movies, harness, position, scout_config, timing_config


LEADER = "j3559h5-b3560h4-standard-long"
MOVIE = HERE / "candidates/faster-lower-roof.fm2"
RETURN = "activation-shift2-down3758"


def rows(path):
    with path.open(newline="") as stream:
        yield from csv.DictReader(stream)


def samples(path, episode):
    return {int(row["frame"]): bytes.fromhex(row["ram_hex"]) for row in rows(path)
            if episode is None or row["episode_id"] == episode}


def observation(frame, b):
    x, camera = position(b)
    return {"frame": frame, "x": x / 16, "y": b[0xCE], "state": b[0x1D], "engine": b[0x0E],
            "raw_speed": b[0x57], "cache": b[0x700], "camera": camera, "separation": x // 16 - camera,
            "warp_control": b[0x6D6]}


def native_batch(folder, expected_config, counters):
    manifest = folder / "run.json"
    report = json.loads(manifest.read_text())
    assert report["status"] == "complete" and report["config"] == expected_config
    assert report["counters"] == counters
    for name in ("trace.csv", "milestones.csv", "episodes.csv"):
        assert report["outputs_sha256"][name] == harness.sha(folder / name)
    return report, {"manifest_sha256": harness.sha(manifest), "trace_sha256": report["outputs_sha256"]["trace.csv"],
                    "source": report["source"], "counters": report["counters"]}


def main():
    check_pins()
    scout = OUT / "scout-001"
    _, native_scout = native_batch(scout, scout_config(), {"episodes": 109, "control_replays": 1,
                                                         "emulated_frames": 18922, "comparison_frames": 140})
    chosen = eligible_movies()
    assert len(chosen) == 4 and harness.sha(MOVIE) == next(iter(chosen.values()))
    native = samples(scout / "trace.csv", LEADER)
    assert (position(native[ROOF]), native[ROOF][0xCE], native[ROOF][0x57]) == ((2834 * 16 + 3, 2704), 65, 40)
    native_scout["qualified_roofs"] = [dict(episode=p.stem, **observation(ROOF, samples(scout / "trace.csv", p.stem)[ROOF]))
                                       for p in chosen]
    pinned = OUT / "fceux-lower-roof-001"
    trace = pinned / "trace.csv"
    replay = json.loads((pinned / "validation.json").read_text())
    tools = json.loads((ROOT / "toolchain.json").read_text())
    assert replay["status"] == "complete" and replay["trace_sha256"] == harness.sha(trace)
    assert replay["hashes"]["movie"] == harness.sha(MOVIE)
    assert replay["hashes"]["emulator"] == tools["fceux"]["binary_sha256"]
    assert replay["hashes"]["rom"] == tools["baseline"]["rom_file_sha256"]
    saved = samples(trace, None)
    assert all(saved[f] == b for f, b in native.items())

    returns = []
    for movie, _ in chosen.items():
        folder = OUT / f"timing-{movie.stem}-001"
        report, batch = native_batch(folder, timing_config(), {"episodes": 17, "control_replays": 1,
                                                               "emulated_frames": 9977, "comparison_frames": 351})
        assert not list(rows(folder / "milestones.csv"))
        batch["scout_episode"] = movie.stem
        batch["changed_histories_with_death_engine"] = sum(row["first_failure_engine"] == "11"
                                                          for row in rows(folder / "episodes.csv")
                                                          if row["episode_id"] != "baseline")
        if movie.stem == LEADER:
            approach = samples(folder / "trace.csv", RETURN)
            before, hit = approach[3698], approach[3699]
            assert (before[0xCE], before[0x1D], before[0x57], before[0x0D] & 128) == (128, 0, 40, 0)
            assert (hit[0x0E], hit[0x16], hit[0x491] & 1, hit[0x4AF], hit[0x4B1]) == (11, 13, 1, 160, 160)
            batch["plant_contact"] = {"episode": RETURN, "movie_sha256": report["candidate_sha256"][RETURN + ".fm2"],
                                      "ground": observation(3698, before), "hit": observation(3699, hit),
                                      "player_box_bottom": hit[0x4AF], "plant_box_top": hit[0x4B1]}
        returns.append(batch)

    summary = {"experiment": "E227", "native_scout": native_scout,
               "fceux": {"trace_sha256": replay["trace_sha256"], "hashes": replay["hashes"],
                         "matched_full_ram_samples": len(native), "selected_observations": [
                             observation(f, saved[f]) for f in (3522, 3557, 3570, 3577, 3585, 3659, ROOF)]},
               "native_returns": returns, "correct_pipe_entries": 0, "correct_playable_four": 0}
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
