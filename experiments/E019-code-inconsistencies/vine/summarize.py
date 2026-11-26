#!/usr/bin/env python3
"""Catalog the nine completed native vine families without rerunning an emulator.

Run from any directory. Original trial dumps remain under local/experiments/E019.
Existing evidence and selected movies are never replaced.
"""
import csv
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
HERE = Path(__file__).resolve().parent
LOCAL = ROOT / "local/experiments/E019"
FAMILIES = ["observe", "approach", "step", "attach", "corner", "roof",
            "touch", "switch", "highswitch"]
EXPECTED_COUNTS = [1, 381, 105, 55, 321, 129, 66, 257, 45]
BOUNDS = {
    "observe": {"intervention": "Explicit inherited no-op only"},
    "approach": {"left_brake_from_7040": [20, 28, 36, 44, 52],
                 "jump_start": list(range(7072, 7145, 4)),
                 "jump_hold": [8, 24], "jump_direction": ["L", "R"]},
    "step": {"jump_start": 7200, "jump_hold": [24, 40],
             "left_delay": list(range(0, 37, 3)), "left_hold": [4, 8, 12, 16]},
    "attach": {"facing_pulse_frame": 7309, "facing_pulse": ["L", "RL"],
               "jump_start": 7310, "left_hold": list(range(8, 41, 4)),
               "jump_hold": [8, 24, 40]},
    "corner": {"left_start": 7301, "jump_start": list(range(7305, 7325)),
               "prejump_facing": ["L", "RL"], "postjump_left_hold": [8, 16, 24, 40],
               "jump_hold": [24, 40]},
    "roof": {"right_start": 7301, "jump_start": list(range(7305, 7321)),
             "right_after_jump": [8, 16, 24, 32], "left_reversal_hold": 20,
             "jump_hold": [24, 40]},
    "touch": {"left_start": 7461, "ordinary_left_control": True,
              "RL_pulse": list(range(7470, 7502)), "following_A_hold": [0, 8]},
    "switch": {"preparation": "Neutral7500, Left7501, neutral7502",
               "mask_bits": "0..63 encode R,L,D,U,B,A; Start/Select released",
               "mask_start": 7503, "mask_holds": [1, 2, 8, 32],
               "continuation": "Neutral through7700"},
    "highswitch": {"preparation": "Neutral7500, Left7501, neutral7502; Up7503 until pulse",
                   "pulse_frame": list(range(7515, 7526)),
                   "pulse_masks": ["...U....", "..D.....", "RL.U....", "RLDU...."],
                   "continuation": "Neutral after one-frame pulse through7900"},
}
SELECTIONS = [
    ("ordinary-left", "touch", "touch-left"),
    ("facing3-low", "touch", "touch-p7499-j0"),
    ("facing3-high", "touch", "touch-p7478-j1"),
    ("facing0-low", "switch", "switch-m03-h1"),
    ("facing0-high", "highswitch", "highswitch-p7522-RLnUnnnn"),
]
CHECKPOINTS = {
    ("touch", "touch-left"): {7461, 7497, 7498, 7499, 7500, 7523, 7547, 7560},
    ("touch", "touch-p7499-j0"): {7498, 7499, 7500, 7513, 7560},
    ("touch", "touch-p7478-j1"): {7478, 7479, 7496, 7497, 7498, 7544, 7545, 7560},
    ("switch", "switch-m03-h1"): {7500, 7501, 7502, 7503, 7504, 7518, 7650, 7700},
    ("highswitch", "highswitch-p7522-RLnUnnnn"):
        {7500, 7501, 7502, 7520, 7521, 7522, 7523, 7592, 7593, 7616, 7617, 7900},
    ("highswitch", "highswitch-p7521-RLnUnnnn"):
        {7520, 7521, 7522, 7523, 7650, 7900},
    ("highswitch", "highswitch-p7522-nnnUnnnn"):
        {7520, 7521, 7522, 7523, 7592, 7593, 7616, 7617, 7900},
    ("highswitch", "highswitch-p7522-RLDUnnnn"):
        {7521, 7522, 7523, 7593, 7617, 7900},
}


def digest(path):
    result = hashlib.sha256()
    with path.open("rb") as source:
        for block in iter(lambda: source.read(1024 * 1024), b""):
            result.update(block)
    return result.hexdigest()


def relative(path):
    return path.relative_to(ROOT).as_posix()


def csv_rows(path):
    with path.open(newline="") as source:
        return list(csv.DictReader(source))


def write_csv(path, data):
    with path.open("x", newline="") as target:
        writer = csv.DictWriter(target, fieldnames=list(data[0]))
        writer.writeheader()
        writer.writerows(data)


def main():
    evidence = HERE / "evidence"
    candidates = HERE / "candidates"
    outputs = [evidence / name for name in
               ["native-screening.csv", "native-checkpoints.csv", "native-summary.json"]]
    outputs += [candidates / (name + ".fm2") for name, _, _ in SELECTIONS]
    existing = [relative(path) for path in outputs if path.exists()]
    if existing:
        raise SystemExit("Refusing to replace existing artifacts: " + ", ".join(existing))

    screening, checkpoints, runs, selected, candidate_data = [], [], [], [], []
    all_hashes = set()
    by_family = {}
    observed_checkpoints = set()
    selection_names = {(family, trial): name for name, family, trial in SELECTIONS}

    for family, expected in zip(FAMILIES, EXPECTED_COUNTS):
        directory = LOCAL / ("vine-" + family + "-001")
        config_path = LOCAL / ("vine-" + family + ".json")
        manifest_path = directory / "run.json"
        manifest = json.loads(manifest_path.read_text())
        config = json.loads(config_path.read_text())
        assert manifest["status"] == "complete", family
        assert (directory / "complete.txt").read_text() == "ok\n", family
        assert manifest["explicit_trials"] == len(config["trials"]) == expected, family
        assert manifest["automatic_controls"] == 2, family
        assert digest(config_path) == manifest["hashes"]["config"], family
        assert digest(Path(manifest["movie"])) == manifest["hashes"]["movie"], family
        assert digest(directory / "results.csv") == manifest["results_sha256"], family
        assert digest(directory / "trace.csv") == manifest["trace_sha256"], family
        assert config["branch_frame"] == manifest["branch_frame"], family
        assert config["end_frame"] == manifest["end_frame"], family
        result_rows = csv_rows(directory / "results.csv")
        expected_ids = ["baseline"] + [trial["id"] for trial in config["trials"]]
        assert [row["id"] for row in result_rows] == expected_ids, family
        result_map = {row["id"]: row for row in result_rows}
        assert result_map["baseline"]["ram_hex"] == result_map["noop"]["ram_hex"], family
        assert config["trials"][0] == {"id": "noop", "edits": []}, family

        hashes = {}
        for trial in config["trials"]:
            hashes[trial["id"]] = digest(directory / "candidates" / (trial["id"] + ".fm2"))
        assert hashes["noop"] == manifest["hashes"]["movie"], family
        all_hashes.update(hashes.values())
        trace_stats = {trial: {"count": 0, "large_page_frames": 0,
                               "max_page": 0, "first_engine1": ""} for trial in expected_ids}
        with (directory / "trace.csv").open(newline="") as source:
            for row in csv.DictReader(source):
                trial = row["id"]
                frame = int(row["frame"])
                stats = trace_stats[trial]
                assert frame == manifest["branch_frame"] + stats["count"] + 1, (family, trial)
                stats["count"] += 1
                stats["max_page"] = max(stats["max_page"], int(row["x_page"]))
                stats["large_page_frames"] += int(int(row["x_page"]) > 8)
                if row["engine"] == "1" and stats["first_engine1"] == "":
                    stats["first_engine1"] = frame
                stats["last"] = row
                if frame in CHECKPOINTS.get((family, trial), set()):
                    observed_checkpoints.add((family, trial, frame))
                    checkpoints.append(dict(family=family,
                                            selection=selection_names.get((family, trial), "boundary-control"),
                                            **row))

        for row in result_rows:
            trial = row["id"]
            stats = trace_stats[trial]
            assert stats["count"] == manifest["end_frame"] - manifest["branch_frame"], (family, trial)
            assert stats["max_page"] == int(row["max_page"]), (family, trial)
            ram = bytes.fromhex(row["ram_hex"])
            assert len(ram) == 2048, (family, trial)
            last = stats["last"]
            screening.append({
                "family": family, "id": trial,
                "entry_kind": "automatic_direct_baseline" if trial == "baseline" else "explicit",
                "movie_sha256": manifest["hashes"]["movie"] if trial == "baseline" else hashes[trial],
                **{key: row[key] for key in ["first_vine", "first_attach", "first_large_page", "max_page"]},
                "large_page_frames": stats["large_page_frames"], "first_engine1": stats["first_engine1"],
                "final_frame": last["frame"], "final_world": last["world"], "final_level": last["level"],
                "final_engine": last["engine"], "final_state": last["state"],
                "final_x_page": last["x_page"], "final_x": last["x"],
                "final_y_high": last["y_high"], "final_y": last["y"],
                "final_facing": last["facing"], "final_ram_sha256": hashlib.sha256(ram).hexdigest(),
            })

        by_family[family] = {"directory": directory, "hashes": hashes, "trace_stats": trace_stats}
        masks = sorted({edit["buttons"] for trial in config["trials"] for edit in trial["edits"]})
        runs.append({
            "family": family, "local_output": relative(directory),
            "local_config": relative(config_path), "config_sha256": digest(config_path),
            "manifest_sha256": digest(manifest_path), "manifest": manifest,
            "job_sha256": digest(directory / "job.lua"),
            "completion_sha256": digest(directory / "complete.txt"),
            "bounds": BOUNDS[family], "configured_masks": masks,
            "explicit_entries": expected, "explicit_inherited_noops": 1,
            "distinct_explicit_movie_hashes": len(set(hashes.values())),
            "explicit_attachment_entries": sum(bool(result_map[trial]["first_attach"]) for trial in hashes),
            "explicit_large_page_entries": sum(bool(result_map[trial]["first_large_page"]) for trial in hashes),
            "control_checks": {
                "savestate_frame_and_full_ram_restore": "passed; asserted before every restored run by worker",
                "automatic_repeated_baseline_final_ram": "passed; worker writes completion only after assertion",
                "explicit_noop_final_ram_matches_direct_baseline": True,
                "explicit_noop_movie_matches_parent": True,
            },
        })

    for key, frames in CHECKPOINTS.items():
        assert all((*key, frame) in observed_checkpoints for frame in frames), key
    for name, family, trial in SELECTIONS:
        info = by_family[family]
        source = info["directory"] / "candidates" / (trial + ".fm2")
        destination = candidates / (name + ".fm2")
        raw = source.read_bytes()
        assert hashlib.sha256(raw).hexdigest() == info["hashes"][trial]
        candidate_data.append((destination, raw))
        selected.append({"selection": name, "family": family, "trial": trial,
                         "source_movie": relative(source), "retained_movie": relative(destination),
                         "movie_sha256": info["hashes"][trial],
                         "input_rows": sum(line.startswith(b"|") for line in raw.splitlines()),
                         "full_original_start_movie": True})

    assert sum(run["explicit_entries"] for run in runs) == 1360
    assert len(screening) == 1369
    summary = {
        "status": "native_complete", "arm_entry_cap": 2048,
        "explicit_entries": 1360, "modified_entries": 1351,
        "explicit_inherited_noops": 9,
        "distinct_explicit_movie_hashes": len(all_hashes),
        "automatic_direct_baselines": 9, "automatic_restoration_repeats": 9,
        "native_screening_rows": len(screening), "native_checkpoint_rows": len(checkpoints),
        "counting_note": "A configured no-op counts as an explicit entry. Each family's direct and repeated baselines are additional controls. Shared movie hashes across families are deduplicated globally.",
        "observed_page_threshold": "first_large_page and large_page_frames use player page >8; this is an observer diagnostic, not a destination or completion predicate",
        "fceux_validation": "Coordinated separately by root; not included in this native catalog",
        "limitations": "After-frame native observations. No instruction-hook evidence, calibrated finish, or time gain is claimed by this catalog. Area reset coordinates are not movement distances.",
        "summarizer_sha256": digest(Path(__file__)),
        "runs": runs, "selected_movies": selected,
    }
    evidence.mkdir(exist_ok=True)
    candidates.mkdir(exist_ok=True)
    for destination, raw in candidate_data:
        with destination.open("xb") as target:
            target.write(raw)
    write_csv(evidence / "native-screening.csv", screening)
    write_csv(evidence / "native-checkpoints.csv", checkpoints)
    with (evidence / "native-summary.json").open("x") as target:
        target.write(json.dumps(summary, indent=2) + "\n")
    print(json.dumps({key: summary[key] for key in ["explicit_entries", "distinct_explicit_movie_hashes",
                                                 "native_screening_rows", "native_checkpoint_rows"]}))


if __name__ == "__main__":
    main()
