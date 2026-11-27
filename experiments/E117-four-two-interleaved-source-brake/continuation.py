#!/usr/bin/env python3
"""Carry the earlier stock NES source-pipe entry into the World 8 warp."""

import argparse
from hashlib import sha256
from itertools import groupby, product
import json
from pathlib import Path
import subprocess
import sys
import tempfile

from scout import HERE, ROOT, OUT, SHARED, movie_rows


SOURCE = HERE / "candidates/earlier-source-pipe.fm2"
SOURCE_HASH = "ac31a126f0854794ec06ce8340b6c69e01fb6bcd2ffa2a65da2868385d29a4cf"
STANDARD = ROOT / "experiments/E017-acceleration-physics/camera/candidates/coast-nine-frame-retimed.fm2"
DROP = ROOT / "experiments/E094-four-two-late-roof-hop/candidates/roof-drop.fm2"
RECORD = ROOT / "movies/reference/happylee-smb-warps-1715M.fm2"
RECORD_HASH = "66f28af696f95f642ae962829d51a4d7071ee3255cf39b277c84c6f3ff6e191b"
DONORS = {
    STANDARD: "d813704d3a11cb7390bf602802cd8e031aa4c0f646188796a4c1d7f54eb1215d",
    DROP: "fcd681b7e2fcf056bb0c687b90a7afd0e4546f03959f7b84a73ec2f598eef329",
}
BRANCH, END = 7684, 7940
N, LB, LA, A, DOWN = "........", ".L....B.", ".L.....A", ".......A", "..D....."


def parent_bytes(family):
    source = SOURCE.read_bytes()
    assert sha256(source).hexdigest() == SOURCE_HASH
    for path, expected in DONORS.items():
        assert sha256(path.read_bytes()).hexdigest() == expected
    standard = movie_rows(STANDARD)
    drop = movie_rows(DROP)
    frame = 0
    out = []
    for line in source.splitlines(keepends=True):
        if not line.startswith(b"|"):
            out.append(line)
            continue
        frame += 1
        if 7238 <= frame <= 7715:
            if family == "drop" and frame <= 7660:
                pad = drop[frame][2]
            else:
                shift = 1 if family == "standard" else 2
                pad = standard[frame + shift - 1][2]
            parts = line.split(b"|")
            parts[2] = pad.encode()
            line = b"|".join(parts)
        out.append(line)
    return b"".join(out)


def full_drop_bytes():
    assert sha256(RECORD.read_bytes()).hexdigest() == RECORD_HASH
    record = movie_rows(RECORD)
    frame = 0
    out = []
    for line in parent_bytes("drop").splitlines(keepends=True):
        if line.startswith(b"|"):
            frame += 1
            if frame >= 7716:
                parts = line.split(b"|")
                donor = record[frame - 1]
                assert parts[1].decode() == donor[1] and parts[3].decode() == donor[3]
                parts[2] = donor[2].encode()
                line = b"|".join(parts)
        out.append(line)
    assert frame == len(record)
    return b"".join(out)


def config():
    trials = []
    for launch, hold, jump, down in product(range(7686, 7692), range(1, 4),
                                            (LA, A), range(7710, 7715)):
        inputs = dict.fromkeys(range(BRANCH + 1, 7716), N)
        inputs.update(dict.fromkeys(range(BRANCH + 1, launch), LB))
        inputs.update(dict.fromkeys(range(launch, launch + hold), jump))
        inputs[down] = DOWN
        edits = []
        for buttons, group in groupby(inputs, key=inputs.__getitem__):
            frames = list(group)
            edits.append(dict(frame=frames[0], length=len(frames), buttons=buttons))
        direction = "left" if jump == LA else "neutral"
        trials.append(dict(id=f"j{launch}-h{hold}-{direction}-d{down}", edits=edits))
    assert len(trials) == len({json.dumps(t["edits"]) for t in trials}) == 180
    pipe = {**SHARED, "0x075f": 7, "0x075c": 0, "0x074e": 1, "0x000e": 3,
            "0x0750": 48, "0x0751": 0, "0x06d6": 6}
    ready = {**pipe, "0x000e": 8, "0x06d6": 0}
    profiles = (("world-eight-latch", 7710, 7720, pipe),
                ("eight-one-ready", 7908, END, ready))
    return dict(
        schema_version=2, branch_frame=BRANCH, end_frame=END, trials=trials,
        milestones=[dict(id=name, kind="diagnostic", start_frame=start,
                         end_frame=end, when=when) for name, start, end, when in profiles],
        references={}, continuations=[],
        trace_windows=[dict(start_frame=7708, end_frame=7716),
                       dict(start_frame=7911, end_frame=7914),
                       dict(start_frame=7932, end_frame=7935)],
        limits=dict(max_episodes=len(trials) + 1,
                    max_emulated_frames=BRANCH + (len(trials) + 2) * (END - BRANCH)),
    )


def run(family, directory, checking):
    movie = directory / f"retimed-{family}.fm2"
    job = directory / f"retimed-{family}.json"
    with movie.open("xb") as stream:
        stream.write(parent_bytes(family))
    with job.open("x") as stream:
        stream.write(json.dumps(config(), indent=2) + "\n")
    mode = ["--check"] if checking else ["--out", str(OUT / f"return-{family}-001"), "--timeout", "180"]
    subprocess.run([sys.executable, "scripts/try_inputs_v2.py", "--movie", str(movie),
                    "--config", str(job), *mode], cwd=ROOT, check=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("family", choices=("standard", "drop"))
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--check", action="store_true")
    mode.add_argument("--export-full", type=Path, metavar="MOVIE")
    args = parser.parse_args()
    if args.export_full:
        if args.family != "drop":
            parser.error("--export-full requires the drop family")
        with args.export_full.open("xb") as stream:
            stream.write(full_drop_bytes())
        return
    if args.check:
        with tempfile.TemporaryDirectory() as temp:
            run(args.family, Path(temp), True)
        return
    run(args.family, OUT, False)


if __name__ == "__main__":
    main()
