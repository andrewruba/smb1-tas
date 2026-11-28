#!/usr/bin/env python3
"""Retain the late stock NES actor while retiming the high-pipe launch."""

from itertools import product
import json
import subprocess
import sys

from loads import B, BRANCH, LB, MOVIE, MOVIE_SHA256, OUT, RB, ROOT, digest, edits, event


END = 16105


def trial(coast, brake, recovery, launch, hold):
    pads = []
    for frame in range(BRANCH + 1, END + 1):
        if brake <= frame < brake + 2:
            buttons = LB
        elif frame == 15985 or 15987 <= frame < 15987 + coast or brake + 2 <= frame < recovery:
            buttons = B
        else:
            buttons = RB
        if 15986 <= frame <= 16006 or launch <= frame < launch + hold:
            buttons = buttons[:-1] + "A"
        pads.append(buttons)
    name = f"c{coast}-l{brake}-r{recovery}-j{launch}-a{hold}"
    return dict(id=name, edits=edits(pads, BRANCH))


def config():
    trials = [trial(*choices) for choices in product(range(9, 14), range(16000, 16004), range(16011, 16014),
                                                     (16037, 16038), range(25, 31))]
    load = event("second-load", 16031, 16038, {"0x0010": 1, "0x0017": 14})
    load["previous"] = {"0x0010": 0}
    stomp = event("second-stomp", 16080, 16102, {"0x0010": 1, "0x0017": 0, "0x009f": 252})
    stomp["previous"] = {"0x0017": 14}
    events = [load, stomp,
              event("west-support", 16035, 16037,
                    {"0x006d": 8, "0x0086": {"min": 52, "max": 68}, "0x001d": 0,
                     "0x00ce": 144, "0x0057": {"min": 25, "max": 40}}),
              event("decorative-support", 16098, END,
                    {"0x006d": 8, "0x0086": {"min": 212, "max": 252}, "0x001d": 0, "0x00ce": 128})]
    windows = ((15984, 15989), (16031, 16039), (16083, 16091), (16097, 16103))
    return dict(schema_version=2, branch_frame=BRANCH, end_frame=END, trials=trials,
                milestones=events, references={}, continuations=[],
                trace_windows=[dict(start_frame=a, end_frame=b) for a, b in windows],
                limits=dict(max_episodes=len(trials) + 1,
                            max_emulated_frames=BRANCH + (len(trials) + 2) * (END - BRANCH)))


def main():
    assert digest(MOVIE) == MOVIE_SHA256
    path = OUT / "retime.json"
    with path.open("x") as stream:
        json.dump(config(), stream, indent=2)
        stream.write("\n")
    subprocess.run([sys.executable, "scripts/try_inputs_v2.py", "--movie", str(MOVIE),
                    "--config", str(path), "--out", str(OUT / "retime-001"), "--timeout", "240"],
                   cwd=ROOT, check=True)


if __name__ == "__main__":
    main()
