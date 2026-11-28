#!/usr/bin/env python3
"""Replay the delayed Paratroopa with measured stock NES footing."""

from itertools import product
import json
import subprocess
import sys

from loads import BRANCH, LB, MOVIE, MOVIE_SHA256, OUT, RB, ROOT, digest, edits, event


END = 16135
BATCH_HASHES = {
    "first": "844cbea3943eabefcca2988bcb7afef05d45191743509b8282532dfa4980751e",
    "second": "b2b79445c94ab90f8b044ee2579ab0d7d7ffaeb7e6183abdad9b758969bddf59",
}
SEEDS = (
    ("one-early", "first", "l16003-n1-r16008-a20", 16035),
    ("one-late", "first", "l16003-n1-r16008-a22", 16037),
    ("one-plant", "second", "l16022-n2-r16031-a22", 16037),
    ("both-one", "first", "l16002-n2-r16011-a22", 16037),
    ("two-100", "first", "l16001-n2-r16012-a22", 16037),
    ("two-156", "first", "l16000-n2-r16012-a22", 16037),
)


def archive():
    receipts = {}
    for source, expected in BATCH_HASHES.items():
        path = OUT / f"{source}-001" / "run.json"
        assert digest(path) == expected
        receipts[source] = json.loads(path.read_text())
    for name, source, episode, branch in SEEDS:
        path = OUT / f"{source}-001" / "candidates" / f"{episode}.fm2"
        assert digest(path) == receipts[source]["candidate_sha256"][path.name]
        pads = [row.split("|")[2] for row in path.read_text().splitlines() if row.startswith("|")]
        yield name, branch, pads[BRANCH:branch]


def config():
    trials = []
    for name, branch, prefix in archive():
        for launch, hold, pulse in product(range(branch + 1, branch + 5), range(22, 34), (0, 16070, 16080)):
            pads = list(prefix)
            for frame in range(branch + 1, END + 1):
                buttons = LB if frame == pulse else RB
                if launch <= frame < launch + hold:
                    buttons = buttons[:-1] + "A"
                pads.append(buttons)
            trials.append(dict(id=f"{name}-j{launch}-a{hold}-p{pulse}", edits=edits(pads, BRANCH)))
    stomp = event("second-stomp", 16072, 16103, {"0x0010": 1, "0x0017": 0, "0x009f": 252})
    stomp["previous"] = {"0x0017": 14}
    events = [stomp,
              event("decorative-support", 16093, 16118,
                    {"0x006d": 8, "0x0086": {"min": 212, "max": 252}, "0x001d": 0, "0x00ce": 128}),
              event("later-floor", 16121, END,
                    {"0x006d": 9, "0x0086": {"min": 36, "max": 65}, "0x001d": 0, "0x00ce": 176})]
    windows = ((16083, 16102), (16113, 16115), (16130, END))
    return dict(schema_version=2, branch_frame=BRANCH, end_frame=END, trials=trials,
                milestones=events, references={}, continuations=[],
                trace_windows=[dict(start_frame=a, end_frame=b) for a, b in windows],
                limits=dict(max_episodes=len(trials) + 1,
                            max_emulated_frames=BRANCH + (len(trials) + 2) * (END - BRANCH)))


def main():
    assert digest(MOVIE) == MOVIE_SHA256
    path = OUT / "bounce.json"
    with path.open("x") as stream:
        json.dump(config(), stream, indent=2)
        stream.write("\n")
    subprocess.run([sys.executable, "scripts/try_inputs_v2.py", "--movie", str(MOVIE),
                    "--config", str(path), "--out", str(OUT / "bounce-001"), "--timeout", "250"],
                   cwd=ROOT, check=True)


if __name__ == "__main__":
    main()
