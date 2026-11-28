#!/usr/bin/env python3
"""Follow a lower return to the last brick in stock NES 4-2."""

import argparse
from hashlib import file_digest
from itertools import groupby, product
import json
from pathlib import Path
import subprocess
import sys


ROOT = Path(__file__).resolve().parents[2]
ARCHIVE = ROOT / "local/experiments/E136"
OUT = ROOT / "local/experiments/E148"
BRANCH, PREFIX_END, END = 7069, 7108, 7139
SEEDS = {"right": "j7040-a16-pre0", "left": "j7042-a14-pre1"}
AREA = {"0x075f": 3, "0x075c": 1, "0x0770": 1, "0x0772": 3, "0x074e": 2,
        "0x000e": 8, "0x00b5": 1, "0x0750": 47, "0x0751": 0}
RB, LB = "R.....B.", ".L....B."


def source(batch, name):
    folder = ARCHIVE / batch
    movie = folder / "candidates" / f"{name}.fm2"
    run = json.loads((folder / "run.json").read_text())
    assert run["status"] == "complete"
    with movie.open("rb") as stream:
        assert file_digest(stream, "sha256").hexdigest() == run["candidate_sha256"][movie.name]
    return movie


def spans(pads):
    frame, result = BRANCH + 1, []
    for mask, group in groupby(pads):
        length = sum(1 for _ in group)
        result.append(dict(frame=frame, length=length, buttons=mask))
        frame += length
    return result


def config(face):
    variants = {}
    pulses = [(0, 0), *product(range(7110, 7118), (2, 4, 6))]
    for coast in (0, 4, 12):
        prefix = source(f"tall-{face}-001", f"hold29-coast{coast:02d}")
        pads = [row.split("|")[2] for row in prefix.read_text().splitlines() if row.startswith("|")]
        initial = pads[BRANCH:PREFIX_END]
        for (first, length), final in product(pulses, range(7119, 7127)):
            if first + length > final:
                continue
            take = tuple(initial + [LB if first <= frame < first + length or frame >= final else RB
                                    for frame in range(PREFIX_END + 1, END + 1)])
            variants.setdefault(take, f"c{coast:02d}-f{first}-n{length}-last{final}")
    assert len(variants) <= 600
    trials = [dict(id=name, edits=spans(pads)) for pads, name in variants.items()]
    profiles = [
        ("upper-support", 7117, 7128, {**AREA, "0x001d": 0, "0x00ce": 112, "0x006d": 5,
                                       "0x0086": {"min": 7, "max": 28}}),
        ("lower-return", 7122, END, {**AREA, "0x00ce": {"min": 120, "max": 143}, "0x006d": 5,
                                     "0x0086": {"min": 29, "max": 31}, "0x0057": 0,
                                     "0x0045": 2, "0x0490": 253, "0x0785": 16}),
    ]
    return dict(schema_version=2, branch_frame=BRANCH, end_frame=END, trials=trials,
                milestones=[dict(id=label, kind="diagnostic", start_frame=first, end_frame=last, when=when)
                            for label, first, last, when in profiles], references={}, continuations=[],
                trace_windows=[dict(start_frame=7116, end_frame=END)],
                limits=dict(max_episodes=len(trials) + 1,
                            max_emulated_frames=BRANCH + (len(trials) + 2) * (END - BRANCH)))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("face", choices=SEEDS)
    args = parser.parse_args()
    OUT.mkdir(parents=True, exist_ok=True)
    parent = source("near-001", SEEDS[args.face])
    path = OUT / f"{args.face}.json"
    job = config(args.face)
    with path.open("x") as stream:
        json.dump(job, stream, indent=2)
        stream.write("\n")
    subprocess.run([sys.executable, "scripts/try_inputs_v2.py", "--movie", str(parent),
                    "--config", str(path), "--out", str(OUT / f"{args.face}-001"), "--timeout", "180"],
                   cwd=ROOT, check=True)


if __name__ == "__main__":
    main()
