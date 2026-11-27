#!/usr/bin/env python3
"""Verify selected 1-2 grounded warp turns from power-on in pinned FCEUX."""

import argparse
import json
from pathlib import Path
import sys


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(HERE.parent / "E097-one-two-wall-release"))
from replay_turn import replay


MOVIES = {
    "grounded-warp": "0d8c0756a764db1ae662aa108b95c98ad4e9ee94af702c8564df7c877aa25bcc",
    "grounded-return": "3034ad7643d010ec768be46c59576c0323f6d01933e718a8e94603b9d5e4280b",
}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("movie", choices=MOVIES)
    parser.add_argument("--attempt", type=int, default=1)
    args = parser.parse_args()
    movie = HERE / f"candidates/{args.movie}.fm2"
    out = ROOT / f"local/experiments/E098/fceux-{args.movie}-{args.attempt:03d}"
    print(json.dumps(replay(movie, MOVIES[args.movie], out, 3586, 3758), indent=2))


if __name__ == "__main__":
    main()
