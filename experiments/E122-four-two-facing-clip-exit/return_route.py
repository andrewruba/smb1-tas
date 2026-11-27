#!/usr/bin/env python3
"""Carry the earlier 4-2 source entry through the World 8 transition."""

import argparse
from pathlib import Path

from scout import HERE, ROOT, digest


SOURCE = HERE / "candidates/source-pipe-7161.fm2"
ROOF = ROOT / "experiments/E118-four-two-roof-foot-return/candidates/capped-fall-coast.fm2"
RECORD = ROOT / "movies/reference/happylee-smb-warps-1715M.fm2"
HASHES = {
    SOURCE: "22a28bbd61ec525eb95d3a5533ac3bada080b489ee66ce642b8186660d437380",
    ROOF: "eb5ddd8834ffc7f8cd5a9f4c533aeeb855e0d13282b6708075320d660f89c947",
    RECORD: "66f28af696f95f642ae962829d51a4d7071ee3255cf39b277c84c6f3ff6e191b",
}


def movie_rows(path):
    return [line.split(b"|") for line in path.read_bytes().splitlines() if line.startswith(b"|")]


def compose():
    for path, expected in HASHES.items():
        assert digest(path) == expected
    roof, record = movie_rows(ROOF), movie_rows(RECORD)
    result = []
    frame = 0
    for line in SOURCE.read_bytes().splitlines(keepends=True):
        if line.startswith(b"|"):
            frame += 1
            if frame >= 7237:
                parts = line.split(b"|")
                donor = roof[frame] if frame <= 7714 else record[frame - 1]
                assert (parts[1], parts[3]) == (donor[1], donor[3])
                parts[2] = donor[2]
                line = b"|".join(parts)
        result.append(line)
    assert frame == len(record)
    return b"".join(result)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("movie", type=Path)
    args = parser.parse_args()
    with args.movie.open("xb") as stream:
        stream.write(compose())


if __name__ == "__main__":
    main()
