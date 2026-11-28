#!/usr/bin/env python3
"""Verify the selected prepared clip replay and summarize the phase trials."""

import json
from pathlib import Path

from phase import OUT, ROOT, archive, digest, result, rows


HERE = Path(__file__).resolve().parent
ROOT_EPISODE = "phase-27-1"
EXIT_EPISODE = "j6798-input-322-a1"


def observations(trace, episode=None):
    return {int(row["frame"]): bytes.fromhex(row["ram_hex"]) for row in rows(trace)
            if episode is None or row["episode_id"] == episode}


def main():
    arithmetic = result()
    native_parent = archive("phase")
    native_exit = archive(f"exit-{ROOT_EPISODE}")
    folder = OUT / "fceux-prepared-clip-exit-001"
    validation = folder / "validation.json"
    record = json.loads(validation.read_text())
    trace = folder / "trace.csv"
    movie = HERE / "candidates/prepared-clip-exit.fm2"
    runtime = json.loads((ROOT / "toolchain.json").read_text())
    assert record["status"] == "complete" and record["trace_sha256"] == digest(trace)
    assert record["hashes"]["rom"] == runtime["baseline"]["rom_file_sha256"]
    assert record["hashes"]["emulator"] == runtime["fceux"]["binary_sha256"]
    assert digest(movie) == record["hashes"]["movie"] == native_exit[1]["candidate_sha256"][f"{EXIT_EPISODE}.fm2"]
    phase = observations(native_parent[2], ROOT_EPISODE)
    exited = observations(native_exit[2], EXIT_EPISODE)
    assert phase[6796] == exited[6796]
    independent = observations(trace)
    combined = phase | exited
    assert all(independent[frame] == ram for frame, ram in combined.items())
    print(json.dumps(dict(arithmetic=arithmetic, replay=dict(
        matching_full_ram_frames=len(combined), movie_sha256=digest(movie),
        trace_sha256=digest(trace), validation_sha256=digest(validation))), indent=2))


if __name__ == "__main__":
    main()
