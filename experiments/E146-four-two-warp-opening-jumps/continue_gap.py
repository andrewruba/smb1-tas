#!/usr/bin/env python3
"""Continue the earlier stock NES gap landing with a grounded run."""

import argparse

from opening import END, MOVIE, MOVIE_SHA, OUT, physics


SHORT_SHA = "1dad0d7fd5492d27e6abb5f124922bc34592cf2f4374fb8f5ad2caa2e064acf2"
FORCE_COAST = {*range(7269, 7281), 7283}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--match-force", action="store_true")
    args = parser.parse_args()
    short = OUT / "opening-001/candidates/opening-01.fm2"
    assert physics.digest(short) == SHORT_SHA
    assert physics.digest(MOVIE) == MOVIE_SHA
    rows = MOVIE.read_bytes().splitlines(keepends=True)
    changed = short.read_bytes().splitlines(keepends=True)
    assert len(rows) == len(changed)
    frame = 0
    for index, row in enumerate(rows):
        if not row.startswith(b"|"):
            continue
        frame += 1
        if frame <= END:
            rows[index] = changed[index]
        elif frame <= 7300:
            parts = row.split(b"|")
            parts[2] = b"......B." if args.match_force and frame in FORCE_COAST else b"R.....B."
            rows[index] = b"|".join(parts)
    assert frame == 17868
    name = "short-run-matched.fm2" if args.match_force else "short-run.fm2"
    with (OUT / name).open("xb") as stream:
        stream.write(b"".join(rows))


if __name__ == "__main__":
    main()
