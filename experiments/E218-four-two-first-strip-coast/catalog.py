#!/usr/bin/env python3
"""Regenerate the first-strip comparison and check both pinned witnesses."""

from hashlib import sha256
import json
from pathlib import Path

from phase import END, OUT, ROOT, VARIANTS, configuration, digest, inspect, pose, references, rows


FIRST = 6885
HERE = Path(__file__).resolve().parent
WITNESSES = {
    "transfer": ("running-transfer-coast", "coast-37", "fceux-transfer-001"),
    "hold": ("west-camera-coast", "coast-19", "fceux-hold-001"),
}


def checked_witness(key, pads, scout, witness, native):
    title, episode, folder = WITNESSES[key]
    path = Path(f"candidates/{title}.fm2")
    movie = HERE / path
    assert episode == witness["episode"]
    assert digest(movie) == digest(scout / "candidates" / f"{episode}.fm2") == witness["movie_sha256"]
    config = configuration(key, pads)
    exact = (json.dumps(config, indent=2) + "\n").encode()
    assert native["hashes_sha256"]["config"] == sha256(exact).hexdigest()
    trial = next(trial for trial in config["trials"] if trial["id"] == episode)
    edits = {edit["frame"]: edit["buttons"] for edit in trial["edits"]}
    played = [row.split("|") for row in movie.read_text().splitlines() if row.startswith("|")]
    assert len(played) == len(pads)
    for frame, (source, actual) in enumerate(zip(pads, played), 1):
        expected = source.copy()
        expected[2] = edits.get(frame, source[2])
        assert actual == expected, frame

    replay = OUT / folder
    receipt = replay / "validation.json"
    trace = replay / "trace.csv"
    report = json.loads(receipt.read_text())
    toolchain = json.loads((ROOT / "toolchain.json").read_text())
    assert report["status"] == "complete" and report["trace_sha256"] == digest(trace)
    assert report["hashes"]["movie"] == digest(movie)
    assert report["hashes"]["emulator"] == toolchain["fceux"]["binary_sha256"]
    assert report["hashes"]["rom"] == native["hashes_sha256"]["rom"] == toolchain["baseline"]["rom_file_sha256"]
    replayed = {frame: ram for _, frame, ram in rows(trace)}
    assert list(replayed) == list(range(FIRST, END + 1))
    observed = {frame: ram for label, frame, ram in rows(scout / "trace.csv") if label == episode and frame >= FIRST}
    assert len(observed) == 88 and all(replayed[frame] == ram for frame, ram in observed.items())
    for label in ("shelf", "first_contact", "fixed_hold", "end"):
        frame = witness[label]["frame"]
        assert pose(frame, replayed[frame]) == witness[label]
    return dict(movie=str(path), episode=episode, matching_full_ram_samples=len(observed),
                start_observation=FIRST, end_observation=END, hashes=report["hashes"],
                trace_sha256=digest(trace), validation_sha256=digest(receipt))


def main():
    _, pads, traces = references()
    evidence = {}
    for key in VARIANTS:
        score = inspect(key, traces)
        scout = OUT / f"{key}-001"
        native = json.loads((scout / "run.json").read_text())
        score["native_hashes"] = native["hashes_sha256"]
        score["original_start_fceux"] = checked_witness(key, pads[key], scout, score["best_bridge"], native)
        evidence[key] = score
    print(json.dumps(evidence, indent=2))


if __name__ == "__main__":
    main()
