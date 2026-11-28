#!/usr/bin/env python3
"""Check the higher west face of the last stock NES 8-2 stair."""

from itertools import product
import json
from pathlib import Path
import subprocess
import sys


ROOT = Path(__file__).resolve().parents[2]
PARENT = ROOT / "experiments/E149-eight-two-inner-island-support"
sys.path.insert(0, str(PARENT))
from island import BUTTONS, digest, edits, event  # noqa: E402


OUT = ROOT / "local/experiments/E150"
MOVIE = PARENT / "candidates/inside-row.fm2"
MOVIE_SHA256 = "0e509a733015ebe4fcf057dd0d1c14cb4f69ef7b9f4feb401a7d97caa0f3429e"
BRANCH, END = 12338, 12370
PROFILES = {"left1": ("lb",), "left4": ("lb",) * 4,
            "coast3": ("lb",) + ("b",) * 3, "coast7": ("lb",) + ("b",) * 7}


def config():
    preparations = [(0, "rb"), *product(range(12339, 12346), ("b", "lb", "lrb"))]
    contacts = [(0, "run"), *product(range(12351, 12362), PROFILES)]
    trials = []
    for (prep_frame, prep), (contact, profile) in product(preparations, contacts):
        pads = [BUTTONS["rb"]] * (END - BRANCH)
        if prep_frame:
            pads[prep_frame - BRANCH - 1] = BUTTONS[prep]
        for offset, key in enumerate(PROFILES.get(profile, ())):
            pads[contact + offset - BRANCH - 1] = BUTTONS[key]
        name = f"p{prep_frame}-{prep}-f{contact}-{profile}"
        trials.append(dict(id=name, edits=edits(pads, BRANCH)))
    events = [
        event("upper-west-stop", 12347, END,
              {"0x00ce": {"min": 96, "max": 153}, "0x0086": {"min": 210, "max": 214},
               "0x0057": 0, "0x0490": 254, "0x0785": 16}),
        event("inward-foot", 12347, END,
              {"0x00ce": {"min": 96, "max": 176}, "0x0086": {"min": 212, "max": 225},
               "0x0057": 0, "0x0490": 253, "0x0785": 16}),
        event("upper-support", 12347, END,
              {"0x001d": 0, "0x00ce": {"min": 96, "max": 176}, "0x0086": {"min": 212, "max": 239}}),
        event("head-depth", 12347, END,
              {"0x00ce": {"min": 80, "max": 177}, "0x0086": {"min": 216, "max": 239}}),
        event("left-probe-depth", 12347, END,
              {"0x00ce": {"min": 80, "max": 177}, "0x0086": {"min": 222, "max": 239}}),
    ]
    return dict(schema_version=2, branch_frame=BRANCH, end_frame=END, trials=trials,
                milestones=events, references={}, continuations=[],
                trace_windows=[dict(start_frame=12348, end_frame=END)],
                limits=dict(max_episodes=len(trials) + 1,
                            max_emulated_frames=BRANCH + (len(trials) + 2) * (END - BRANCH)))


def main():
    assert digest(MOVIE) == MOVIE_SHA256
    OUT.mkdir(parents=True, exist_ok=True)
    path = OUT / "entry.json"
    with path.open("x") as stream:
        json.dump(config(), stream, indent=2)
        stream.write("\n")
    subprocess.run([sys.executable, "scripts/try_inputs_v2.py", "--movie", str(MOVIE),
                    "--config", str(path), "--out", str(OUT / "entry-001"), "--timeout", "210"],
                   cwd=ROOT, check=True)


if __name__ == "__main__":
    main()
