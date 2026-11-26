#!/usr/bin/env python3
"""Read-only reproduction of the 59-field E013/E025 comparison.

All aliases compare raw integer CSV values directly, without coordinate
conversion, signedness conversion, resampling or frame-offset correction.
"""
import csv
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
HERE = Path(__file__).resolve().parent
E013 = "local/experiments/E013/fceux-baseline-001/trace.csv"
E025 = "local/experiments/E025/fresh-r000-001/trace.csv"
# Map E013 names (left) to E025 names (right).
LITERAL = ("world", "level", "mode", "task", "engine", "area_type",
           "area_pointer", "x_page", "x", "x_sub", "y", "y_high", "state",
           "camera_page", "camera_x")
ALIASES = {name: name for name in LITERAL}
ALIASES.update({"entrance_page": "entrance", "x_speed": "speed"})
for slot in range(6):
    for field in ("flag", "id", "state", "page", "x", "y", "dir"):
        ALIASES[f"{field}{slot}"] = f"enemy_{field}{slot}"


def read_rows(path):
    with path.open() as stream:
        rows = list(csv.DictReader(stream))
    result = {int(row["frame"]): row for row in rows}
    assert len(result) == len(rows), f"duplicate frames in {path}"
    return result


def main():
    facts = json.loads((HERE / "facts.json").read_text())
    for name in (E013, E025):
        observed = hashlib.sha256((ROOT / name).read_bytes()).hexdigest()
        assert observed == facts["input_sha256"][name], f"hash mismatch: {name}"
    reference, observed = read_rows(ROOT / E013), read_rows(ROOT / E025)
    assert list(reference) == list(range(12080, 13251))
    assert len(ALIASES) == 59
    comparisons = 0
    for frame, expected in reference.items():
        actual = observed[frame]
        for old, new in ALIASES.items():
            a, b = int(expected[old]), int(actual[new])
            assert a == b, (frame, old, new, a, b)
            comparisons += 1
    assert comparisons == 69089
    report = {"status": "passed", "frames": len(reference),
              "first_frame": min(reference), "last_frame": max(reference),
              "literal_fields": len(LITERAL), "mapped_fields": len(ALIASES),
              "matching_values": comparisons, "E013_to_E025": ALIASES}
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
