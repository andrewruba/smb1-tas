#!/usr/bin/env python3
"""Carry the earlier 4-2 upper-floor contacts to the source approach."""

import argparse
from itertools import product
import json
import subprocess
import sys

from nudge import HERE, LB, OUT, RB, ROOM, ROOT, digest, spans


DONOR = ROOT / "experiments/E117-four-two-interleaved-source-brake/candidates/verified-standard-return.fm2"
DONOR_SHA = "a98f40b4baf33cf0e1e7a2fe37c58f11009da2455edfb3aff21485c48f089834"
SEEDS = {
    "phase3": "79755b90e7c0bc38bb96d102519eda9dcb343408f31dd2198b13058f2fcea271",
    "wider": "474dd8ffd3217fe54fb481a37e4a21a0fcf10fb76ea84c9b13e9b90b3f4e9e39",
}
BRANCH, END = 6813, 7152


def config():
    pads_donor = [line.split("|")[2] for line in DONOR.read_text().splitlines() if line.startswith("|")]
    trials = []
    for preparation, hold, offset in product(range(6814, 6819), range(1, 7), range(-3, 2)):
        handoff = 6837 + offset
        pads = dict.fromkeys(range(BRANCH + 1, handoff), RB)
        pads[preparation] = LB
        pads.update(dict.fromkeys(range(preparation + 1, preparation + hold + 1), "R.....BA"))
        pads.update({frame: pads_donor[frame - offset - 1] if frame - offset <= END else RB
                     for frame in range(handoff, END + 1)})
        trials.append(dict(id=f"p{preparation}-a{hold}-offset{offset + 3}", edits=spans(pads)))
    assert len(trials) == len({json.dumps(trial["edits"]) for trial in trials}) == 150
    events = (("settled-recovery", 6843, 6843, {**ROOM, "0x0057": 40, "0x001d": 0, "0x00ce": 112}),
              ("source-approach", END, END, {**ROOM, "0x0057": 40, "0x006d": 5,
                                             "0x0086": {"min": 40, "max": 76}, "0x0750": 47, "0x0751": 0}))
    return dict(schema_version=2, branch_frame=BRANCH, end_frame=END, trials=trials,
                milestones=[dict(id=name, kind="diagnostic", start_frame=first, end_frame=last, when=when)
                            for name, first, last, when in events], references={}, continuations=[],
                trace_windows=[dict(start_frame=lo, end_frame=hi) for lo, hi in
                               ((6813, 6826), (6843, 6843), (7149, 7152))],
                limits=dict(max_episodes=len(trials) + 1,
                            max_emulated_frames=BRANCH + (len(trials) + 2) * (END - BRANCH)))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("seed", choices=SEEDS)
    args = parser.parse_args()
    movie = HERE / "candidates" / f"{args.seed}-early-floor.fm2"
    assert digest(DONOR) == DONOR_SHA and digest(movie) == SEEDS[args.seed]
    path = OUT / f"carry-{args.seed}.json"
    with path.open("x") as stream:
        json.dump(config(), stream, indent=2)
        stream.write("\n")
    subprocess.run([sys.executable, "scripts/try_inputs_v2.py", "--movie", str(movie), "--config", str(path),
                    "--out", str(OUT / f"carry-{args.seed}-001"), "--timeout", "180"], cwd=ROOT, check=True)


if __name__ == "__main__":
    main()
