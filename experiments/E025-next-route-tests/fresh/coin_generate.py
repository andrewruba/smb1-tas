#!/usr/bin/env python3
"""Define E025's17-entry coin/contact timing gate; change controller A only."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
MOVIE = ROOT / "movies/reference/happylee-smb-warps-1715M.fm2"
PARENT_SHA256 = "66f28af696f95f642ae962829d51a4d7071ee3255cf39b277c84c6f3ff6e191b"


def build():
    assert hashlib.sha256(MOVIE.read_bytes()).hexdigest() == PARENT_SHA256
    masks = [line.split("|")[2] for line in MOVIE.read_text().splitlines() if line.startswith("|")]
    trials = [{"id": "inherited-noop", "edits": []}]
    for jump in range(6770, 6774):
        for hold in range(1, 5):
            edits = []
            for frame in range(6770, 6777):
                mask = masks[frame - 1][:-1] + ("A" if jump <= frame < jump + hold else ".")
                if edits and edits[-1]["buttons"] == mask:
                    edits[-1]["length"] += 1
                else:
                    edits.append(dict(frame=frame, length=1, buttons=mask))
            trials.append(dict(id=f"j{jump}-h{hold}", edits=edits))
    assert len(trials) == 17
    return dict(branch_frame=6769, end_frame=6843, trials=trials)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    spec = importlib.util.spec_from_file_location("e025_coin_harness", ROOT / "scripts/try_inputs.py")
    harness = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(harness)
    _, lines, indices, inputs = harness.read_movie(MOVIE)
    config = build()
    harness.validate_config(config, inputs)
    movies = [harness.edited_movie(lines, indices, trial) for trial in config["trials"]]
    assert movies[0] == movies[8] == MOVIE.read_bytes()  # inherited and j6771-h4
    assert len({hashlib.sha256(data).digest() for data in movies}) == 16
    args.out.parent.mkdir(parents=True, exist_ok=True)
    with args.out.open("x") as stream:
        stream.write(json.dumps(config, indent=2) + "\n")
    print("17 entries:15 changed movies,2 baseline-input entries;6769→6843")


if __name__ == "__main__":
    main()
