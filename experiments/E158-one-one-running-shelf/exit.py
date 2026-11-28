#!/usr/bin/env python3
"""Build the shorter-middle-hop NES 1-1 movie from R000."""

import argparse
from hashlib import sha256
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
PARENT = ROOT / "movies/reference/happylee-smb-warps-1715M.fm2"
PARENT_HASH = "66f28af696f95f642ae962829d51a4d7071ee3255cf39b277c84c6f3ff6e191b"
EDITS = {711: b"R.......", 731: b"R.....B.", 732: b".......A",
         733: b".......A", 734: b"........"}


def movie():
    source = PARENT.read_bytes()
    assert sha256(source).hexdigest() == PARENT_HASH
    frame = 0
    for line in source.splitlines(keepends=True):
        if line.startswith(b"|"):
            frame += 1
            if frame in EDITS:
                fields = line.split(b"|")
                assert len(fields[2]) == 8 and fields[2] != EDITS[frame]
                fields[2] = EDITS[frame]
                line = b"|".join(fields)
        yield line
    assert frame > max(EDITS)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("out", type=Path)
    args = parser.parse_args()
    with args.out.open("xb") as stream:
        stream.writelines(movie())
