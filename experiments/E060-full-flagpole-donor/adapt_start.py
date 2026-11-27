#!/usr/bin/env python3
"""Build two fixed adapted donor tests, not unchanged cross-core verification."""
import argparse
import hashlib
import json
from pathlib import Path

import convert


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
SOURCE_SHA256 = "bdf3a04da70314659ba7f54d69849bf23c859579a3a5d80d15c335a1f3222090"
OUTPUTS = {
    "title42": HERE / "source/destroyer3886-title42.fm2",
    "control197": HERE / "source/destroyer3886-control197.fm2",
}
NEUTRAL = b"|0|........|........||\n"
START = b"|0|....T...|........||\n"


def require(condition, message):
    if not condition:
        raise ValueError(message)


def reconstruct():
    raw = convert.SOURCE.with_suffix(".fm2").read_bytes()
    require(hashlib.sha256(raw).hexdigest() == SOURCE_SHA256,
            "Original converted donor checksum mismatch")
    require(raw == convert.reconstruct(), "Original donor is not the exact BK2 conversion")
    lines = raw.splitlines(keepends=True)
    first = next(i for i, line in enumerate(lines) if line.startswith(b"|"))
    header, original = lines[:first], lines[first:]
    require(len(original) == 29193 and all(line.startswith(b"|0|") for line in original),
            "Expected 29193 command-free original rows")
    require(original[32] == START and original[41] == NEUTRAL,
            "Expected Start33 and neutral42 in original donor")
    require(all(row == NEUTRAL for frame, row in enumerate(original[:195], 1) if frame != 33),
            "Unexpected original pre-gameplay input")
    require(original[195:197] == [b"|0|RL....B.|........||\n", b"|0|R.....BA|........||\n"],
            "Expected original gameplay masks at196/197")

    title = list(original)
    title[32], title[41] = NEUTRAL, START
    require([i + 1 for i, (a, b) in enumerate(zip(original, title)) if a != b] == [33, 42],
            "Title adaptation changes more than rows33/42")
    require(title[195:] == original[195:], "Title adaptation changes gameplay rows")
    delayed = title[:195] + [NEUTRAL] + title[195:]
    require(len(delayed) == 29194 and delayed[196:] == original[195:],
            "Control adaptation fails exact one-row shift")
    require(delayed[:195] == title[:195] and delayed[195] == NEUTRAL,
            "Control adaptation changes its fixed prefix")
    comments = {
        "title42": "clear Start33; press Start42; every other input row unchanged",
        "control197": "title42 plus neutral row196; shift original rows196..29193 to197..29194",
    }
    result = {}
    for name, rows in (("title42", title), ("control197", delayed)):
        extra = (
            "comment adaptation E060 " + name + ": " + comments[name] + "\n"
            "comment adaptation_source_sha256 " + SOURCE_SHA256 + "\n"
            "comment adaptation_status New adapted donor test; not unchanged cross-core verification; playback unverified\n"
        ).encode("ascii")
        result[name] = b"".join(header) + extra + b"".join(rows)
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true",
                        help="Reconstruct both fixed adaptations and compare without writing")
    args = parser.parse_args()
    try:
        movies = reconstruct()
        if args.check:
            for name, path in OUTPUTS.items():
                require(path.read_bytes() == movies[name], "Changed adapted movie: " + name)
        else:
            require(all(not path.exists() for path in OUTPUTS.values()),
                    "Adapted output already exists; use --check")
            (HERE / "source").mkdir(exist_ok=True)
            for name, path in OUTPUTS.items():
                with path.open("xb") as destination:
                    destination.write(movies[name])
        print(json.dumps({
            "status": "checked" if args.check else "created",
            "new_input_histories": 2,
            "original_cross_core_sync_verified": False,
            "source_sha256": SOURCE_SHA256,
            "movies": {name: {
                "path": path.relative_to(ROOT).as_posix(),
                "sha256": hashlib.sha256(movies[name]).hexdigest(),
                "input_rows": sum(line.startswith(b"|") for line in movies[name].splitlines()),
            } for name, path in OUTPUTS.items()},
        }, indent=2))
    except (ValueError, KeyError, TypeError, OSError) as exc:
        parser.exit(1, "Adaptation error: " + str(exc) + "\n")


if __name__ == "__main__":
    main()
