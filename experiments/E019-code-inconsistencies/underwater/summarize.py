#!/usr/bin/env python3
"""Retain compact evidence from the fixed 12-entry pilot and five native traces."""
import csv
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
HERE = Path(__file__).resolve().parent
LOCAL = ROOT / "local/experiments/E019"
FIELDS = ["frame", "world", "level", "mode", "task", "engine", "state",
          "x_page", "x", "x_sub", "x_speed", "x_force", "y", "y_page",
          "y_speed", "facing", "moving", "side_timer", "camera_page",
          "camera_x", "area_type", "area_pointer", "entrance_page"]
SELECTIONS = [
    ("early-one", 17430, "right-01-then-neutral"),
    ("early-four", 17430, "right-04-then-neutral"),
    ("late-four", 17589, "right-04-then-neutral"),
    ("late-eight", 17589, "right-08-then-neutral"),
    ("parent", None, None),
]


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def rows(path):
    with path.open(newline="") as source:
        return list(csv.DictReader(source))


def write_json(path, value):
    with path.open("x") as target:
        target.write(json.dumps(value, indent=2) + "\n")


def main():
    evidence = HERE / "evidence"
    candidates = HERE / "candidates"
    evidence.mkdir(exist_ok=True)
    candidates.mkdir(exist_ok=True)
    screening, runs, hashes = [], [], set()
    for branch in (17430, 17589):
        directory = LOCAL / f"underwater-{branch}-001"
        manifest = json.loads((directory / "run.json").read_text())
        assert manifest["status"] == "complete"
        assert len(manifest["config"]["trials"]) == 6
        assert (directory / "complete.txt").read_text() == "ok\n"
        observed = rows(directory / "results.csv")
        assert len(observed) == 7
        assert observed[0]["ram_sha256"] == observed[1]["ram_sha256"]
        for row in observed:
            screening.append(dict(branch_frame=branch, **row))
        hashes.update(manifest["candidate_sha256"].values())
        runs.append({"local_output": directory.relative_to(ROOT).as_posix(),
                     "manifest": manifest,
                     "results_sha256": digest(directory / "results.csv"),
                     "runner_log_sha256": digest(directory / "runner.log")})

    checkpoints, replays = [], []
    for name, branch, trial in SELECTIONS:
        directory = LOCAL / f"underwater-trace-{name}-001"
        meta = json.loads((directory / "probe.json").read_text())
        trace = rows(directory / "trace.csv")
        assert meta["status"] == "complete"
        assert meta["trace_sha256"] == digest(directory / "trace.csv")
        entry = next((r for r in trace if r["engine"] == "2"), None)
        ready = next((r for r in trace if all(r[k] == v for k, v in {
            "world": "7", "level": "3", "mode": "1", "task": "3",
            "engine": "8", "area_type": "3", "x_page": "16"}.items())), None)
        if branch is not None:
            source = LOCAL / f"underwater-{branch}-001/candidates/{trial}.fm2"
            retained = candidates / f"{name}.fm2"
            with retained.open("xb") as target:
                target.write(source.read_bytes())
            assert digest(retained) == meta["movie_sha256"]
            source_path = source.relative_to(ROOT).as_posix()
            retained_path = retained.relative_to(HERE).as_posix()
            frames = set(range(branch, branch + 13))
        else:
            source_path = "experiments/E012-weird-code-effects/candidates/lr-stuck.fm2"
            retained_path = None
            frames = {17430, 17431, 17589, 17590, 17591, 17629, 17848, 18000}
        frames.add(18000)
        for event in (entry, ready):
            if event:
                frame = int(event["frame"])
                frames.update((frame - 1, frame, frame + 1))
        for row in trace:
            if int(row["frame"]) in frames:
                checkpoints.append(dict(selection=name, **{k: row[k] for k in FIELDS}))
        replays.append({"selection": name, "source_movie": source_path,
                        "retained_movie": retained_path,
                        "local_output": directory.relative_to(ROOT).as_posix(),
                        "first_engine2": int(entry["frame"]) if entry else None,
                        "first_final_room_control": int(ready["frame"]) if ready else None,
                        "metadata": meta})

    assert len(hashes) == 11
    for path, data in [(evidence / "screening.csv", screening),
                       (evidence / "checkpoints.csv", checkpoints)]:
        with path.open("x", newline="") as target:
            writer = csv.DictWriter(target, fieldnames=list(data[0]))
            writer.writeheader()
            writer.writerows(data)
    write_json(evidence / "run-summary.json", {
        "status": "native_complete", "arm_entry_cap": 512,
        "explicit_entries": 12, "modified_entries": 10,
        "explicit_inherited_noops": 2, "distinct_explicit_movie_hashes": 11,
        "automatic_direct_baselines": 2, "automatic_restoration_repeats": 2,
        "read_only_original_start_native_replays": 5,
        "fceux_validation": "Coordinated separately by root; not included here",
        "runs": runs, "selected_replays": replays,
        "limitations": "Native after-frame evidence; no collision instruction hooks, full-run finish or time gain claimed.",
    })
    print("Retained 12-entry evidence, five read-only replay summaries, and four selected movies.")


if __name__ == "__main__":
    main()
