#!/usr/bin/env python3
"""Follow the deepest saved shallow foot stops at the stock 8-2 stair."""

from itertools import product
import json
import subprocess
import sys

from entry import BRANCH, BUTTONS, END, MOVIE, MOVIE_SHA256, OUT, ROOT, digest, edits, event


HOP = OUT / "hop-001"
SEEDS = {"y70": "p12349-b-j12344-a1", "y69": "p12349-b-j12342-a2"}
STOP, LAST_CONTACT = 12356, 12360
MASKS = ("b", "lb", "rb", "lrb")


def prefix(name, run):
    path = HOP / "candidates" / f"{name}.fm2"
    assert digest(path) == run["candidate_sha256"][path.name]
    pads = [row.split("|")[2] for row in path.read_text().splitlines() if row.startswith("|")]
    return pads[BRANCH:STOP]


def config():
    run_path = HOP / "run.json"
    assert digest(run_path) == "774c1b87b7ddefb0308b5e20e6aac7d6ab7aa2384f458fc393c465d037800bf9"
    run = json.loads(run_path.read_text())
    trials = []
    for seed, episode in SEEDS.items():
        start = prefix(episode, run)
        for keys in product(MASKS, repeat=LAST_CONTACT - STOP):
            pads = start + [BUTTONS[key] for key in keys] + [BUTTONS["rb"]] * (END - LAST_CONTACT)
            trials.append(dict(id=f"{seed}-{'-'.join(keys)}", edits=edits(pads, BRANCH)))
    events = [
        event("inward-foot", STOP + 1, END,
              {"0x00ce": {"min": 69, "max": 79}, "0x0086": {"min": 212, "max": 225},
               "0x0057": 0, "0x0490": 253, "0x0785": 16}),
        event("inner-support", STOP + 1, END,
              {"0x001d": 0, "0x00ce": 80, "0x0086": {"min": 212, "max": 239}}),
        event("head-depth", STOP + 1, END,
              {"0x00ce": {"min": 64, "max": 128}, "0x0086": {"min": 216, "max": 239}}),
        event("left-probe-depth", STOP + 1, END,
              {"0x00ce": {"min": 64, "max": 128}, "0x0086": {"min": 222, "max": 239}}),
    ]
    return dict(schema_version=2, branch_frame=BRANCH, end_frame=END, trials=trials,
                milestones=events, references={}, continuations=[],
                trace_windows=[dict(start_frame=12350, end_frame=END)],
                limits=dict(max_episodes=len(trials) + 1,
                            max_emulated_frames=BRANCH + (len(trials) + 2) * (END - BRANCH)))


def main():
    assert digest(MOVIE) == MOVIE_SHA256
    path = OUT / "inward.json"
    with path.open("x") as stream:
        json.dump(config(), stream, indent=2)
        stream.write("\n")
    subprocess.run([sys.executable, "scripts/try_inputs_v2.py", "--movie", str(MOVIE),
                    "--config", str(path), "--out", str(OUT / "inward-001"), "--timeout", "210"],
                   cwd=ROOT, check=True)


if __name__ == "__main__":
    main()
