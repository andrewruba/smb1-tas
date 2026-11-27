#!/usr/bin/env python3
"""Try second jumps from verified east-pipe landings in 8-4."""
import argparse
from hashlib import sha256
from itertools import product

from search import GROUND, JUMP, OUT, PLAY, RUN, config, event, press, run


END = 16134
SEEDS = {
    "left": (16048, "j16013-immediate-h18", "e1f9398321594c33d864101105ab7bde31c6ad5831e000f9ffde8cac867146eb"),
    "right": (16048, "j16014-run-h17", "2e9186299ec08e9eb9c25e3a85d1667fad9ed62e504b61c89d12557eec8c0b31"),
    "later-left": (16049, "j16013-immediate-h19", "65aad41c8c5d2eff9304b19602eb3378f23afd0948960a7de5d73f97a9493b65"),
    "lip": (16051, "j16014-left-h20", "ab7c3e2bff0c339bd1dad976ba28f282f0a66fb972c7b9d82578f5005823f453"),
}


def plan(branch):
    trials = []
    for jump, hold, (label, mask) in product(range(branch + 1, 16053), range(1, 33),
                                               (("run", JUMP), ("coast", ".......A"))):
        edits = []
        if jump > branch + 1:
            edits.append(press(branch + 1, jump - branch - 1, RUN))
        edits += [press(jump, hold, mask), press(jump + hold, END - jump - hold + 1, RUN)]
        trials.append(dict(id=f"j{jump}h{hold}-{label}", edits=edits))
    milestones = [
        dict(event("second_jump", branch + 1, 16052,
                   {**PLAY, "0x001d": 1, "0x00ce": {"min": 128, "max": 143}}),
             previous={"0x001d": 0, "0x00ce": 144}),
        event("decorative_pipe", 16095, 16117, {**GROUND, "0x00ce": 128,
                                               "0x0086": {"min": 212, "max": 255}, "0x0057": 40}),
        event("far_floor", 16123, END, {**GROUND, "0x006d": 9, "0x00ce": 176,
                                       "0x0086": {"min": 32, "max": 48}, "0x0057": 40}),
    ]
    return config(branch, END, trials, milestones, ((branch + 1, 16053), (16097, 16119), (16128, END)))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("seed", choices=SEEDS)
    args = parser.parse_args()
    branch, name, digest = SEEDS[args.seed]
    movie = OUT / "first-jumps-001/candidates" / f"{name}.fm2"
    assert sha256(movie.read_bytes()).hexdigest() == digest
    run(f"transfer-{args.seed}", movie, plan(branch))


if __name__ == "__main__":
    main()
