#!/usr/bin/env python3
"""Measure Aknell's downloaded FM2 using the E182 split definitions."""

import argparse
from hashlib import sha256
import json
from pathlib import Path
import sys


ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "local/experiments/E196"
SOURCE = ROOT / "local/reference/aknell-warps-638402414833450012.fm2"
SOURCE_HASH = "0f5697f547e5d8f8ac93b0d0c5d6c440ebd0c483ae5c8eada0a1b02277abafa5"
BASE_MOVIE = ROOT / "movies/reference/happylee-smb-warps-1715M.fm2"
BASE_HASH = "66f28af696f95f642ae962829d51a4d7071ee3255cf39b277c84c6f3ff6e191b"
MOVIE = OUT / "aknell.fm2"
sys.path.insert(0, str(ROOT / "experiments/E182-public-warps-comparison"))
from catalog import BASELINE, summarize
from prepare import adapt


def checked_movie():
    raw = SOURCE.read_bytes()
    assert sha256(raw).hexdigest() == SOURCE_HASH
    return adapt(raw, 17868)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("step", choices=("prepare", "report"))
    args = parser.parse_args()
    expected = checked_movie()
    if args.step == "prepare":
        OUT.mkdir(parents=True, exist_ok=True)
        if MOVIE.exists():
            assert MOVIE.read_bytes() == expected
        else:
            MOVIE.write_bytes(expected)
        print(sha256(expected).hexdigest())
        return

    assert MOVIE.read_bytes() == expected
    assert sha256(BASE_MOVIE.read_bytes()).hexdigest() == BASE_HASH
    baseline = summarize(BASELINE, BASE_MOVIE)
    assert baseline["checkpoints"]["displayed axe"]["frame"] == 17868
    result = summarize(OUT / "aknell-001", MOVIE)
    difference = {section: baseline["elapsed_frames"][section] - elapsed
                  for section, elapsed in result["elapsed_frames"].items()}
    absolute = {section: baseline["checkpoints"][section]["frame"] - data["frame"]
                for section, data in result["checkpoints"].items()}
    print(json.dumps(dict(public_input_sha256=SOURCE_HASH, replay=result,
                          elapsed_frames_saved_vs_R000=difference,
                          absolute_frames_saved_vs_R000=absolute), indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()
