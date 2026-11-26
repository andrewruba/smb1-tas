#!/usr/bin/env python3
"""Define one six-entry E019 side-pipe repair batch; never run an emulator."""
import argparse
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
PARENT = ROOT / "experiments/E012-weird-code-effects/candidates/lr-stuck.fm2"
PARENT_SHA256 = "e9d7b9b640b96354f4b6decbd4cb7c9cf7451a6d8f9bddf955295ee87bfd4fbe"
BRANCHES = (17430, 17589)
LENGTHS = (1, 2, 4, 8, 16)
END_FRAME = 18000
TARGET = {
    "0x075f": 7,
    "0x075c": 3,
    "0x0770": 1,
    "0x0772": 3,
    "0x000e": 8,
    "0x074e": 3,
    "0x006d": 16,
}


def generate(branch):
    if branch not in BRANCHES:
        raise ValueError("Only the two predeclared branch frames are permitted")
    raw = PARENT.read_bytes()
    if hashlib.sha256(raw).hexdigest() != PARENT_SHA256:
        raise ValueError("E012 parent movie differs from the pinned retained artifact")
    rows = [line.split("|") for line in raw.decode("ascii").splitlines()
            if line.startswith("|")]
    if len(rows) != 17868:
        raise ValueError("Expected the retained 17,868-row parent")
    if any(row[3].strip(". ") for row in rows[branch:]):
        raise ValueError("Expected neutral controller 2 throughout the suffix")

    # The unchanged harness supplies neutral input after EOF. Do not create
    # edits past row 17868 or append synthetic rows to the retained movie.
    last_editable = min(END_FRAME, len(rows))
    trials = [{"id": "inherited-noop", "edits": []}]
    for length in LENGTHS:
        first = branch + 1
        neutral_start = first + length
        trials.append({
            "id": f"right-{length:02d}-then-neutral",
            "edits": [
                {"frame": first, "length": length, "buttons": "R......."},
                {"frame": neutral_start,
                 "length": last_editable - neutral_start + 1,
                 "buttons": "........"},
            ],
        })
    return {"branch_frame": branch, "end_frame": END_FRAME,
            "target": dict(TARGET), "trials": trials}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--branch", type=int, choices=BRANCHES, required=True)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    config = generate(args.branch)
    args.out.parent.mkdir(parents=True, exist_ok=True)
    with args.out.open("x") as destination:
        destination.write(json.dumps(config, indent=2) + "\n")
    print(f"Defined six entries at branch {args.branch}; parent: {PARENT}")


if __name__ == "__main__":
    main()
