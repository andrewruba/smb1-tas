#!/usr/bin/env python3
"""Compare earlier jumps from the verified lower 8-3 ground approach."""

from hashlib import file_digest
import json
from pathlib import Path
import subprocess
import sys


ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "local/experiments/E138"
MOVIE = (ROOT / "experiments/E074-eight-three-lower-flag-approach"
         / "candidates/lower-tie.fm2")
MOVIE_SHA = "2380b19cfacdf5de5eea2bb02fa8021f5cc74aabecd1a6270a80fae6ac992799"
BRANCH, LAST_EDIT, END = 14456, 14492, 15255
RUN, JUMP = "R.....B.", "R.....BA"
EIGHT_THREE = {"0x075f": 7, "0x075c": 2, "0x0770": 1, "0x0772": 3, "0x074e": 1}
EIGHT_FOUR = {**EIGHT_THREE, "0x075c": 3, "0x074e": 3, "0x000e": 8, "0x006d": 0}


def jump(start, last_a):
    spans = [(BRANCH + 1, start, RUN), (start, last_a + 1, JUMP),
             (last_a + 1, LAST_EDIT + 1, RUN)]
    return dict(id=f"a{start}-h{last_a - start + 1}",
                edits=[dict(frame=first, length=stop - first, buttons=pad)
                       for first, stop, pad in spans if first < stop])


def config():
    with MOVIE.open("rb") as stream:
        assert file_digest(stream, "sha256").hexdigest() == MOVIE_SHA
    trials = [jump(start, last_a) for start in range(BRANCH + 1, 14483)
              for last_a in range(start, LAST_EDIT + 1)]
    assert len(trials) == 611
    events = [
        dict(id="attach", kind="diagnostic", start_frame=14485, end_frame=14542,
             when={**EIGHT_THREE, "0x000e": {"min": 4, "max": 5}, "0x001d": 3},
             previous={"0x000e": 8}),
        dict(id="engine5", kind="diagnostic", start_frame=14485, end_frame=14610,
             when={**EIGHT_THREE, "0x000e": 5}),
        dict(id="conversion", kind="diagnostic", start_frame=14485, end_frame=14750,
             when={**EIGHT_THREE, "0x000e": 5, "0x0746": 2}),
        dict(id="timer", kind="diagnostic", start_frame=14710, end_frame=15060,
             when={**EIGHT_THREE, "0x000e": 5, "0x0746": 4}, previous={"0x0746": 3}),
        dict(id="playable", kind="section", start_frame=14880, end_frame=END,
             when=EIGHT_FOUR),
    ]
    return dict(schema_version=2, branch_frame=BRANCH, end_frame=END, trials=trials,
                milestones=events, references={}, continuations=[],
                watches={"clock_hundreds": "0x07f8", "clock_tens": "0x07f9", "clock_ones": "0x07fa"},
                trace_windows=[dict(start_frame=14487, end_frame=14492)],
                limits=dict(max_episodes=len(trials) + 1,
                            max_emulated_frames=BRANCH + (len(trials) + 2) * (END - BRANCH)))


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    path = OUT / "earlier.json"
    with path.open("x") as stream:
        json.dump(config(), stream, indent=2)
        stream.write("\n")
    subprocess.run([sys.executable, "scripts/try_inputs_v2.py", "--movie", str(MOVIE),
                    "--config", str(path), "--out", str(OUT / "earlier-001"), "--timeout", "240"],
                   cwd=ROOT, check=True)


if __name__ == "__main__":
    main()
