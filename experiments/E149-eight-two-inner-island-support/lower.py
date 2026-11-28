#!/usr/bin/env python3
"""Try to pass the west edge of the final stock 8-2 island on a lower row."""

from itertools import product
import json
import subprocess
import sys

from actor import MOVIE, MOVIE_SHA256
from island import BUTTONS, OUT, ROOT, digest, edits, event


BRANCH, END = 12257, 12338


def trial(first, length, recover, pivot, jump, hold=6, jump_only=False):
    pads = []
    for frame in range(BRANCH + 1, END + 1):
        if frame == 12258:
            movement = "l"
        elif first <= frame < first + length or frame in (pivot, pivot + 3):
            movement = "lb"
        elif first + length <= frame < recover:
            movement = "b"
        elif pivot < frame <= pivot + 4:
            movement = "n"
        else:
            movement = "rb"
        buttons = BUTTONS[movement]
        if jump and jump <= frame < jump + hold:
            if jump_only:
                buttons = BUTTONS["n"]
            buttons = buttons[:-1] + "A"
        elif 12259 <= frame <= 12290:
            buttons = buttons[:-1] + "A"
        pads.append(buttons)
    suffix = f"-only{hold}" if jump_only else ""
    return dict(id=f"from{first}-n{length}-r{recover}-p{pivot}-j{jump}{suffix}", edits=edits(pads, BRANCH))


def config():
    brakes = [pair for first, length in ((12271, 7), (12275, 8))
              for pair in product(range(first - 1, first + 2), range(length - 1, length + 2))]
    trials = [trial(*brake, recover, pivot, jump) for brake, recover, pivot, jump in
              product(brakes, (12300, 12301, 12302), (12313, 12314), (0, 12316, 12317, 12318))]
    trials.extend(trial(first, length, 12301, 12313, 12316, hold, jump_only=True)
                  for (first, length), hold in product(((12271, 7), (12275, 8)), (1, 3)))
    demote = event("demotion", 12289, 12309, {"0x000f": 1, "0x0016": 0})
    demote["previous"] = {"0x0016": 14}
    events = [
        demote,
        event("west-face", 12310, 12325,
              {"0x00ce": {"min": 101, "max": 131}, "0x0086": {"min": 160, "max": 171},
               "0x0785": 16}),
        event("inside-lower-row", 12312, END,
              {"0x001d": 0, "0x00ce": 128, "0x0086": {"min": 164, "max": 191}}),
        event("east-lower-lip", 12314, END,
              {"0x001d": 0, "0x00ce": 192, "0x0086": {"min": 190, "max": 211}}),
        event("lower-next-stair", 12314, END,
              {"0x001d": 0, "0x00ce": 192, "0x0086": {"min": 212, "max": 255}}),
    ]
    return dict(schema_version=2, branch_frame=BRANCH, end_frame=END, trials=trials,
                milestones=events, references={}, continuations=[],
                trace_windows=[dict(start_frame=12295, end_frame=12323)],
                limits=dict(max_episodes=len(trials) + 1,
                            max_emulated_frames=BRANCH + (len(trials) + 2) * (END - BRANCH)))


def main():
    assert digest(MOVIE) == MOVIE_SHA256
    OUT.mkdir(parents=True, exist_ok=True)
    path = OUT / "lower.json"
    with path.open("x") as stream:
        json.dump(config(), stream, indent=2)
        stream.write("\n")
    subprocess.run([sys.executable, "scripts/try_inputs_v2.py", "--movie", str(MOVIE),
                    "--config", str(path), "--out", str(OUT / "lower-001"), "--timeout", "180"],
                   cwd=ROOT, check=True)


if __name__ == "__main__":
    main()
