#!/usr/bin/env python3
"""Verify the completed E128 steering and earlier-brake batches."""

from collections import Counter
import csv
from hashlib import sha256
import json

import brake
import steer
from steer import MOVIE, MOVIE_SHA, OUT, ROOT, digest


def rows(path):
    with path.open(newline="") as stream:
        yield from csv.DictReader(stream)


def point(frame, ram):
    assert len(ram) == 2048
    x = 256 * ram[0x6D] + ram[0x86]
    camera = 256 * ram[0x71A] + ram[0x71C]
    raw = ram[0x57]
    return dict(frame=frame, x=x + ram[0x400] / 256, y=ram[0xCE], camera=camera,
                integer_separation=x - camera, raw_speed=raw if raw < 128 else raw - 256,
                cached_speed=ram[0x700], force=ram[0x705], facing=ram[0x33],
                moving=ram[0x45], state=ram[0x1D], collision=ram[0x490],
                side_timer=ram[0x785], pointer=ram[0x750], entrance=ram[0x751])


def matches(ram, condition):
    for address, value in condition.items():
        observed = ram[int(address, 16)]
        if isinstance(value, dict):
            if not value["min"] <= observed <= value["max"]:
                return False
        elif observed != value:
            return False
    return True


def batch(label, config, parent_pads, rom_sha, parent_samples):
    folder = OUT / f"{label}-001"
    manifest = folder / "run.json"
    run = json.loads(manifest.read_text())
    branch, end = config["branch_frame"], config["end_frame"]
    trials = {trial["id"]: trial for trial in config["trials"]}
    expected = {"baseline", *trials}
    assert run["status"] == "complete" and run["config"] == config
    hashes = run["hashes_sha256"]
    assert hashes["movie"] == MOVIE_SHA and hashes["rom"] == rom_sha
    assert hashes["config"] == digest(OUT / f"{label}.json")
    outputs = {name: digest(folder / name) for name in ("complete.txt", "episodes.csv", "milestones.csv", "trace.csv")}
    assert all(run["outputs_sha256"][name] == value for name, value in outputs.items())
    counters = dict(episodes=len(expected), control_replays=1,
                    emulated_frames=config["limits"]["max_emulated_frames"], comparison_frames=end - branch)
    assert run["counters"] == counters
    marker = dict(line.split("=", 1) for line in (folder / "complete.txt").read_text().splitlines())
    assert marker == {"status": "ok", **{key: str(value) for key, value in counters.items()}}

    movie_hashes = {name.removesuffix(".fm2"): value for name, value in run["candidate_sha256"].items()}
    assert set(movie_hashes) == expected and movie_hashes["baseline"] == MOVIE_SHA
    duplicates = sorted(episode for episode in trials if movie_hashes[episode] == MOVIE_SHA)
    noops = sorted(episode for episode, trial in trials.items()
                   if all(edit["length"] == 1 and edit["buttons"] == parent_pads[edit["frame"] - 1]
                          for edit in trial["edits"]))
    assert duplicates == noops
    assert run["distinct_movie_count"] == len(set(movie_hashes.values())) == len(expected) - len(duplicates)

    terminal = {}
    failures = Counter()
    for row in rows(folder / "episodes.csv"):
        episode = row["episode_id"]
        assert episode in expected and episode not in terminal
        assert row["parent_episode"] == ("" if episode == "baseline" else "baseline")
        assert (int(row["branch_frame"]), int(row["end_frame"])) == (branch, end)
        ram = bytes.fromhex(row["terminal_ram_hex"])
        assert len(ram) == 2048
        terminal[episode] = sha256(ram).hexdigest()
        if row["first_failure_frame"]:
            failures[row["first_failure_engine"]] += 1
    assert set(terminal) == expected
    assert all(terminal[episode] == terminal["baseline"] for episode in duplicates)

    definitions = {condition["id"]: condition for condition in config["milestones"]}
    sample_frames = {frame for window in config["trace_windows"]
                     for frame in range(window["start_frame"], window["end_frame"] + 1)}
    sampled = {}
    first_sampled_matches = {}
    for row in rows(folder / "trace.csv"):
        episode, frame = row["episode_id"], int(row["frame"])
        assert episode in expected and frame in sample_frames and (episode, frame) not in sampled
        ram = bytes.fromhex(row["ram_hex"])
        assert len(ram) == 2048
        sampled[episode, frame] = checksum = sha256(ram).hexdigest()
        if episode == "baseline":
            assert parent_samples.setdefault(frame, checksum) == checksum
        if frame == end:
            assert terminal[episode] == checksum
        for name, definition in definitions.items():
            if definition["start_frame"] <= frame <= definition["end_frame"] and matches(ram, definition["when"]):
                first_sampled_matches.setdefault((episode, name), frame)
    assert len(sampled) == len(expected) * len(sample_frames)
    assert all(sampled[episode, frame] == sampled["baseline", frame]
               for episode in duplicates for frame in sample_frames)

    seen = set()
    changed = {}
    baseline = {}
    for row in rows(folder / "milestones.csv"):
        episode, name, frame = row["episode_id"], row["milestone_id"], int(row["frame"])
        assert episode in expected and (episode, name) not in seen
        seen.add((episode, name))
        definition = definitions[name]
        assert definition["start_frame"] <= frame <= definition["end_frame"]
        assert frame <= first_sampled_matches.get((episode, name), frame)
        ram = bytes.fromhex(row["ram_hex"])
        checksum = sha256(ram).hexdigest()
        assert checksum == row["ram_sha256"] == sampled.get((episode, frame), checksum)
        assert row["kind"] == definition["kind"] and matches(ram, definition["when"])
        position = point(frame, ram)
        if episode == "baseline":
            baseline[name] = position
        elif episode in duplicates:
            assert baseline[name] == position
        else:
            changed.setdefault(name, []).append(dict(batch=label, trial=episode, **position))
    assert set(baseline) == set(definitions)
    assert first_sampled_matches.keys() <= seen
    data = dict(run_sha256=digest(manifest), config_sha256=hashes["config"],
                outputs_sha256=outputs, counters=counters, distinct_movies=run["distinct_movie_count"],
                configured_trials=len(trials), parent_duplicates=duplicates,
                changed_trials=len(trials) - len(duplicates), first_failures_by_engine=dict(failures),
                milestone_counts={name: len(changed.get(name, [])) for name in definitions})
    return data, baseline, changed, movie_hashes


def summarize(batches, milestones):
    summary = {}
    for name in milestones:
        events = [p for _, _, found, _ in batches.values() for p in found.get(name, [])]
        earliest = min(events, key=lambda p: (p["frame"], -p["x"], -p["integer_separation"]))
        farthest = max(events, key=lambda p: (p["x"], -p["frame"], p["integer_separation"]))
        summary[name] = dict(count=len(events), by_frame=dict(sorted(Counter(p["frame"] for p in events).items())),
                             earliest=earliest, farthest=farthest)
        if name == "upper-floor":
            separated = [p for p in events if p["integer_separation"] >= 132]
            summary[name]["at_least_132_pixels"] = dict(
                count=len(separated),
                earliest=min(separated, key=lambda p: (p["frame"], -p["x"], -p["integer_separation"])),
                farthest=max(separated, key=lambda p: (p["x"], -p["frame"], p["integer_separation"])),
            )
    return summary


def main():
    assert digest(MOVIE) == MOVIE_SHA
    parent_pads = [row.split("|")[2] for row in MOVIE.read_text().splitlines() if row.startswith("|")]
    rom_sha = json.loads((ROOT / "toolchain.json").read_text())["baseline"]["rom_file_sha256"]
    inputs = {
        "steering": {f"steer-{group}": steer.config(group) for group in range(8)},
        "earlier_brake": {f"brake-{hold}": brake.config(hold) for hold in brake.HOLDS},
    }
    parent_samples = {}
    result = {}
    for family, configs in inputs.items():
        batches = {label: batch(label, config, parent_pads, rom_sha, parent_samples)
                   for label, config in configs.items()}
        _, baseline, _, _ = next(iter(batches.values()))
        assert all(p == baseline for _, p, _, _ in batches.values())
        milestones = summarize(batches, baseline)
        selected = {}
        for results in milestones.values():
            examples = [results["earliest"], results["farthest"]]
            if "at_least_132_pixels" in results:
                threshold = results["at_least_132_pixels"]
                examples.extend((threshold["earliest"], threshold["farthest"]))
            for example in examples:
                label, trial = example["batch"], example["trial"]
                path = OUT / f"{label}-001/candidates/{trial}.fm2"
                candidate_hash = batches[label][3][trial]
                assert digest(path) == candidate_hash
                selected[f"{label}/{trial}"] = candidate_hash

        batch_data = {label: data for label, (data, _, _, _) in batches.items()}
        result[family] = dict(
            configured_trials=sum(data["configured_trials"] for data in batch_data.values()),
            changed_trials=sum(data["changed_trials"] for data in batch_data.values()),
            restored_controls=sum(data["counters"]["control_replays"] for data in batch_data.values()),
            emulated_frames=sum(data["counters"]["emulated_frames"] for data in batch_data.values()),
            baseline=baseline, milestones=milestones, selected_movie_sha256=selected, batches=batch_data,
        )
    assert result["steering"]["baseline"] == result["earlier_brake"]["baseline"]
    return dict(parent_movie_sha256=MOVIE_SHA, rom_sha256=rom_sha,
                distinct_baseline_trace_frames=len(parent_samples), **result)


if __name__ == "__main__":
    print(json.dumps(main(), indent=2))
