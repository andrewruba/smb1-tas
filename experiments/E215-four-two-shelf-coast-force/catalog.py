#!/usr/bin/env python3
"""Summarize the bounded 4-2 run and check the original-start witness."""

from hashlib import sha256
import json
from pathlib import Path

from coast import (BRANCH, END, OUT, ROOT, baseline, configuration, digest, input_rows,
                   inspect, pose, rows, schedules)


def main():
    parent, line = baseline()
    plans = schedules(parent)
    report = inspect(plans, line)
    scout = OUT / "coast-001"
    native = json.loads((scout / "run.json").read_text())
    hashes = native["hashes_sha256"]
    config = (json.dumps(configuration(plans), indent=2) + "\n").encode()
    assert hashes["config"] == sha256(config).hexdigest()
    assert native["distinct_movie_count"] == len(plans) + 1

    witness = report["best_changed_coast"]
    episode = witness["episode"]
    assert episode == "coast-09-right-6946"
    movie = Path(__file__).resolve().parent / "candidates/closest-changed-coast.fm2"
    assert witness["movie_sha256"] == digest(movie)
    assert digest(scout / f"candidates/{episode}.fm2") == digest(movie)
    inputs = input_rows(movie)
    assert len(inputs) == len(parent)
    for frame, (before, after) in enumerate(zip(parent, inputs), 1):
        expected = before.copy()
        expected[2] = plans[episode].get(frame, before[2])
        assert after == expected, frame

    fceux = OUT / "fceux-coast-09-6946-002"
    trace = fceux / "trace.csv"
    validation_path = fceux / "validation.json"
    validation = json.loads(validation_path.read_text())
    toolchain = json.loads((ROOT / "toolchain.json").read_text())
    assert validation["status"] == "complete"
    assert validation["hashes"]["movie"] == digest(movie)
    assert validation["hashes"]["rom"] == hashes["rom"] == toolchain["baseline"]["rom_file_sha256"]
    assert validation["hashes"]["emulator"] == toolchain["fceux"]["binary_sha256"]
    assert validation["trace_sha256"] == digest(trace)
    replay = {frame: ram for _, frame, ram in rows(trace)}
    assert list(replay) == list(range(BRANCH, END + 1))
    assert replay[BRANCH] == line[BRANCH]
    observed = {frame: ram for label, frame, ram in rows(scout / "trace.csv") if label == episode}
    assert len(observed) == 116 and all(replay[frame] == ram for frame, ram in observed.items())
    for key in ("shelf", "last_contact", "held", "end"):
        frame = witness[key]["frame"]
        assert pose(frame, replay[frame]) == witness[key]

    report["native_hashes"] = hashes
    report["original_start_fceux"] = dict(
        movie=str(movie.relative_to(Path(__file__).resolve().parent)), episode=episode,
        start_observation=BRANCH, end_observation=END, matching_full_ram_samples=len(observed),
        hashes=validation["hashes"], trace_sha256=validation["trace_sha256"],
        validation_sha256=digest(validation_path),
    )
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
