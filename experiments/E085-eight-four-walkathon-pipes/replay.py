#!/usr/bin/env python3
"""Verify and replay an unchanged R000 or walkathon movie with the E017 observer."""
import argparse
from hashlib import sha256
from pathlib import Path
import subprocess
import sys


ROOT = Path(__file__).resolve().parents[2]
CASES = {
    "r000": ("movies/reference/happylee-smb-warps-1715M.fm2",
             "66f28af696f95f642ae962829d51a4d7071ee3255cf39b277c84c6f3ff6e191b", 10000, 17868),
    "older": ("local/reference/happylee-walkathon-1332M.fm2",
              "eb92b73290823315a3f36a5e1263e754016d9db2613ec8d3fcaf005f206892ce", 13000, 24472),
    "newer": ("experiments/E043-screen-edge-ending/source/mars608-happylee-10180S.fm2",
              "5c0e6031e36509fc0638dfd0ff440162459a49a742441e3cdb9f02f602c3b59a", 13000, 24429),
}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("case", choices=CASES)
    args = parser.parse_args()
    movie, digest, start, end = CASES[args.case]
    assert sha256((ROOT / movie).read_bytes()).hexdigest() == digest
    subprocess.run([
        sys.executable, "experiments/E017-acceleration-physics/physics/trace.py",
        "--movie", movie, "--start", str(start), "--end", str(end),
        "--out", f"local/experiments/E085/{args.case}-001",
    ], cwd=ROOT, check=True)


if __name__ == "__main__":
    main()
