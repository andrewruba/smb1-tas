#!/usr/bin/env python3
"""Check lower brick contacts after the two fast stock NES 4-2 pipe jumps."""

import argparse
from itertools import product
import json
import subprocess
import sys

from near import AREA, OUT, ROOT, digest, spans


END = 7152
SEEDS = {"air": ("left", "hold31-coast00", 7108), "roof": ("right", "hold28-coast00", 7107)}
RB, LB, B, LR, R = "R.....B.", ".L....B.", "......B.", "RL....B.", "R......."


def plan(seed):
    side, label, branch = SEEDS[seed]
    directory = OUT / f"tall-{side}-001"
    movie = directory / "candidates" / f"{label}.fm2"
    assert digest(movie) == json.loads((directory / "run.json").read_text())["candidate_sha256"][movie.name]
    distinct = {}
    if seed == "air":
        for brake, coast, recovery, last in product(range(7109, 7119), (RB, B), range(7124, 7130), (LB, B)):
            pads = [coast] * (brake - branch - 1)
            pads += [LB] * (recovery - brake - 1) + [last]
            pads += [RB] * (END - recovery + 1)
            distinct.setdefault(tuple(pads), f"l{brake}-n{int(coast == B)}-r{recovery}-b{int(last == B)}")
    else:
        for depart, coast, recovery in product((R, RB, LR, LB), range(7), range(7124, 7134)):
            pads = [depart] + [B] * coast + [LB] * (recovery - branch - 2 - coast) + [RB] * (END - recovery + 1)
            distinct.setdefault(tuple(pads), f"d{(R, RB, LR, LB).index(depart)}-n{coast}-r{recovery}")
    inherited = [line.split("|")[2] for line in movie.read_text().splitlines() if line.startswith("|")]
    distinct.pop(tuple(inherited[branch:END]), None)
    assert all(len(pads) == END - branch for pads in distinct)
    trials = [dict(id=name, edits=spans(pads, branch)) for pads, name in distinct.items()]
    solid_band = {**AREA, "0x006d": 5, "0x0086": {"min": 0, "max": 32}, "0x00ce": {"min": 117, "max": 135}}
    events = [
        dict(id="brick-hold", kind="diagnostic", start_frame=7121, end_frame=7138,
             when={**solid_band, "0x0785": 16}),
        dict(id="source-approach", kind="diagnostic", start_frame=7152, end_frame=7152,
             when={**AREA, "0x006d": 5, "0x0750": 47, "0x0751": 0}),
    ]
    cfg = dict(schema_version=2, branch_frame=branch, end_frame=END, trials=trials,
               milestones=events, references={}, continuations=[],
               trace_windows=[dict(start_frame=7120, end_frame=7152)],
               limits=dict(max_episodes=len(trials) + 1,
                           max_emulated_frames=branch + (len(trials) + 2) * (END - branch)))
    return movie, cfg


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("seed", choices=SEEDS)
    args = parser.parse_args()
    movie, cfg = plan(args.seed)
    path = OUT / f"brick-{args.seed}.json"
    with path.open("x") as stream:
        json.dump(cfg, stream, indent=2)
        stream.write("\n")
    subprocess.run([sys.executable, "scripts/try_inputs_v2.py", "--movie", str(movie),
                    "--config", str(path), "--out", str(OUT / f"brick-{args.seed}-001"),
                    "--timeout", "180"], cwd=ROOT, check=True)


if __name__ == "__main__":
    main()
