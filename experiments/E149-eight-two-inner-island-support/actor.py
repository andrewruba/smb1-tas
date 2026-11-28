#!/usr/bin/env python3
"""Change where the last stock 8-2 Paratroopa becomes a walking Koopa."""

from itertools import product
import json
import subprocess
import sys

from island import BUTTONS, OUT, ROOT, digest, edits, event


MOVIE = ROOT / "experiments/E015-bill-route-rebuild/double-stomp/candidates/slot0-completed.fm2"
MOVIE_SHA256 = "9c742106b2cc283b8870dfc6af09e759819b25697f7a2ca4f8e20cbc7fd3590c"
BRANCH, END = 12253, 12336


def config():
    trials = []
    for prep, first, last, hold in product(("l", "rb"), range(12281, 12287),
                                            range(12290, 12297), range(30, 34)):
        pads = []
        for frame in range(BRANCH + 1, END + 1):
            if frame == 12257:
                movement = prep
            else:
                movement = "lb" if first <= frame <= last else "rb"
            buttons = BUTTONS[movement]
            if 12258 <= frame < 12258 + hold:
                buttons = buttons[:-1] + "A"
            pads.append(buttons)
        trials.append(dict(id=f"{prep}-from{first}-to{last}-a{hold}", edits=edits(pads, BRANCH)))
    for first, recover, pivot in product((12280, 12281), (12308, 12309), (12314, 12315)):
        pads = []
        for frame in range(BRANCH + 1, END + 1):
            if frame == 12257:
                movement = "l"
            elif first <= frame < first + 8 or frame == pivot:
                movement = "lb"
            elif first + 8 <= frame < recover:
                movement = "b"
            elif pivot < frame <= pivot + 2:
                movement = "n"
            else:
                movement = "rb"
            buttons = BUTTONS[movement]
            if 12258 <= frame <= 12289:
                buttons = buttons[:-1] + "A"
            pads.append(buttons)
        trials.append(dict(id=f"coast-{first}-r{recover}-p{pivot}", edits=edits(pads, BRANCH)))
    demotion = event("demotion", 12289, 12309, {"0x000f": 1, "0x0016": 0})
    demotion["previous"] = {"0x0016": 14}
    events = [
        demotion,
        event("west-face", 12306, 12329,
              {"0x00ce": {"min": 101, "max": 115}, "0x0086": {"min": 160, "max": 171},
               "0x0785": 16}),
        event("inside-support", 12310, END,
              {"0x001d": 0, "0x00ce": 112, "0x0086": {"min": 164, "max": 191}}),
        event("inside-lower-row", 12310, END,
              {"0x001d": 0, "0x00ce": 128, "0x0086": {"min": 164, "max": 191}}),
        event("lower-next-stair", 12310, END,
              {"0x001d": 0, "0x00ce": 192, "0x0086": {"min": 212, "max": 255}}),
    ]
    return dict(schema_version=2, branch_frame=BRANCH, end_frame=END, trials=trials,
                milestones=events, references={}, continuations=[],
                trace_windows=[dict(start_frame=12292, end_frame=12324)],
                limits=dict(max_episodes=len(trials) + 1,
                            max_emulated_frames=BRANCH + (len(trials) + 2) * (END - BRANCH)))


def main():
    assert digest(MOVIE) == MOVIE_SHA256
    OUT.mkdir(parents=True, exist_ok=True)
    path = OUT / "actor.json"
    with path.open("x") as stream:
        json.dump(config(), stream, indent=2)
        stream.write("\n")
    subprocess.run([sys.executable, "scripts/try_inputs_v2.py", "--movie", str(MOVIE),
                    "--config", str(path), "--out", str(OUT / "actor-001"), "--timeout", "180"],
                   cwd=ROOT, check=True)


if __name__ == "__main__":
    main()
