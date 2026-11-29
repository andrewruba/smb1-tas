#!/usr/bin/env python3
"""Apply E200's checked stock NES movement bound to measured shelf states."""

import json
from pathlib import Path
import sys


ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "experiments/E200-four-two-clip-jump-edge"))
from bound import search, verify_control  # noqa: E402


def main():
    _, checks = verify_control()
    advances, results = 0, {}
    for row in json.load(sys.stdin):
        maximum, steps = search(row["frame"], row["x16"], tuple(row["motion"]), 2_000_000 - advances)
        advances += steps
        results[row["id"]] = maximum / 16
    print(json.dumps(dict(control_matches=checks, advances=advances, maxima=results)))


if __name__ == "__main__":
    main()
