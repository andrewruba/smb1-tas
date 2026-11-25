#!/usr/bin/env python3
"""Reproduce E001: repeat baseline, trim/pad neutral tail, remove final jump."""
import argparse
import csv
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts"))
from measure_timing import measure
from try_inputs import read_movie, digest


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    out = args.out.resolve()
    movie = ROOT / "movies/reference/happylee-smb-warps-1715M.fm2"
    raw, lines, indices, inputs = read_movie(movie)
    assert digest(raw) == "66f28af696f95f642ae962829d51a4d7071ee3255cf39b277c84c6f3ff6e191b"
    out.mkdir(parents=True, exist_ok=False)
    variants = out / "movies"
    variants.mkdir()
    cases = [("baseline-a", raw), ("baseline-b", raw),
             ("trim-neutral", b"".join(lines[:indices[17849 - 1] + 1])),
             ("pad-neutral", raw + b"|0|........|........||\n" * 21),
             ("remove-final-jump", b"".join(lines[:indices[17843 - 1] + 1]))]
    rows = []
    for name, data in cases:
        path = variants / (name + ".fm2")
        path.write_bytes(data)
        result = measure(path, out / name)
        events = result["events"]
        row = {"case": name, "input_rows": result["input_rows"],
               "last_active_row": result["last_active_row"],
               "axe_frame": events.get("axe_handler"),
               "display_frame": result["published_convention_frame"],
               "underwater_ready": result["underwater_ready_frame"],
               "ending_frame": events.get("late_ending"),
               "full_completion": result["full_completion"],
               "movie_sha256": result["hashes"]["movie"],
               "trace_sha256": result["trace_sha256"]}
        rows.append(row)
        print(json.dumps(row), flush=True)
    with (out / "controls.csv").open("w", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]))
        writer.writeheader(); writer.writerows(rows)
    # These are explicit control expectations, not a general scoring formula.
    for row in rows[:4]:
        assert (row["axe_frame"], row["display_frame"], row["underwater_ready"], row["ending_frame"], row["full_completion"]) == (17867,17868,16719,18757,True), row
    assert rows[0]["trace_sha256"] == rows[1]["trace_sha256"], "Repeated FCEUX RAM traces differ"
    assert rows[-1]["axe_frame"] is None and not rows[-1]["full_completion"], "Negative control unexpectedly completed"
    print("PASS: baseline reproducibility, neutral-tail invariance, and missing-jump negative control")


if __name__ == "__main__":
    main()
