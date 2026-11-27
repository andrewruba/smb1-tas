#!/usr/bin/env python3
"""Verify Mario's direct 1-2 drop and warp mapping from original power-on."""

import argparse
import json
import sys

from search import HERE, OUT


sys.path.insert(0, str(HERE.parent / "E097-one-two-wall-release"))
from replay_turn import replay


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--attempt", type=int, default=1)
    args = parser.parse_args()
    movie = HERE / "candidates/direct-drop.fm2"
    digest = "b9f9bfc3cd22eaabc0997d81371a2f43defbf26d58aed0eecb39136f88f57681"
    output = OUT / f"fceux-direct-drop-{args.attempt:03d}"
    print(json.dumps(replay(movie, digest, output, 3661, 3758), indent=2))


if __name__ == "__main__":
    main()
