#!/usr/bin/env python3
"""Carry the two earlier 4-2 exits through the running recovery."""

import argparse
from itertools import product
import json
from pathlib import Path
import subprocess
import sys
import tempfile

from scout import HERE, LB, OUT, RB, ROOM, ROOT, digest, spans


BRANCH, END = 6814, 7152
DONOR = ROOT / "experiments/E117-four-two-interleaved-source-brake/candidates/verified-standard-return.fm2"
DONOR_SHA = "a98f40b4baf33cf0e1e7a2fe37c58f11009da2455edfb3aff21485c48f089834"
SEEDS = {
    "facing": ("facing-acceleration", "20fda0632b106ff8bbce557a7d68f9228f7feaaa6d31aa444122f5ee9c35ff77"),
    "correction": ("third-clip-correction", "4d4442e60aa111d6d13fd8e2662ef5e57d364af5f27cce43e7c1c4a0cdc33418"),
}


def config():
    pads_donor = [line.split("|")[2] for line in DONOR.read_text().splitlines() if line.startswith("|")]
    trials = []
    for prep, hold, offset in product(range(6815, 6820), range(1, 5), (-2, -1, 0, 1)):
        handoff = 6837 + offset
        pads = dict.fromkeys(range(BRANCH + 1, handoff), RB)
        pads[prep] = LB
        pads.update(dict.fromkeys(range(prep + 1, prep + hold + 1), "R.....BA"))
        pads.update({f: pads_donor[f - offset - 1] if f - offset <= END else RB for f in range(handoff, END + 1)})
        trials.append(dict(id=f'p{prep}-h{hold}-offset{offset+2}', edits=spans(pads)))
    assert len(trials) == len({json.dumps(trial["edits"]) for trial in trials}) == 80
    events = (("settled-recovery", 6843, 6843, {**ROOM, "0x0057": 40, "0x001d": 0, "0x00ce": 112}),
              ("source-approach", 7152, 7152, {**ROOM, "0x0057": 40, "0x006d": 5,
                                               "0x0086": {"min": 40, "max": 76}, "0x0750": 47, "0x0751": 0}))
    return dict(schema_version=2, branch_frame=BRANCH, end_frame=END, trials=trials,
                milestones=[dict(id=name, kind="diagnostic", start_frame=lo, end_frame=hi, when=when)
                            for name, lo, hi, when in events], references={}, continuations=[],
                trace_windows=[dict(start_frame=lo, end_frame=hi) for lo, hi in
                               ((6814, 6823), (6843, 6843), (7149, 7152))],
                limits=dict(max_episodes=len(trials) + 1,
                            max_emulated_frames=BRANCH + (len(trials) + 2) * (END - BRANCH)))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("seed", choices=SEEDS)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    name, expected = SEEDS[args.seed]
    movie = HERE / "candidates" / f"{name}.fm2"
    assert digest(DONOR) == DONOR_SHA and digest(movie) == expected
    command = [sys.executable, "scripts/try_inputs_v2.py", "--movie", str(movie)]
    job = config()
    if args.check:
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "carry.json"
            path.write_text(json.dumps(job, indent=2) + "\n")
            subprocess.run([*command, "--config", str(path), "--check"], cwd=ROOT, check=True)
        return
    path = OUT / f"carry-{args.seed}.json"
    with path.open("x") as stream:
        stream.write(json.dumps(job, indent=2) + "\n")
    subprocess.run([*command, "--config", str(path), "--out", str(OUT / f"carry-{args.seed}-001"),
                    "--timeout", "180"], cwd=ROOT, check=True)


if __name__ == "__main__":
    main()
