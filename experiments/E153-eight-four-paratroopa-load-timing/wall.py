#!/usr/bin/env python3
"""Try the raised pipe from the new running decorative-pipe landings."""

from itertools import product
import json
import subprocess
import sys

from loads import B, BRANCH, LB, MOVIE, MOVIE_SHA256, OUT, RB, ROOT, digest, edits, event


SUPPORT, END = 16114, 16168
SOURCE = OUT / "overplant-001"
SOURCE_SHA256 = "92a1e2cde76e84a1708051638c0027025595fc00627e97195e7b1f85d8aa886a"
SEEDS = ("s0-j16036a1-k16071a31", "s0-j16037a1-k16071a31")


def prefixes():
    path = SOURCE / "run.json"
    assert digest(path) == SOURCE_SHA256
    run = json.loads(path.read_text())
    for index, name in enumerate(SEEDS):
        movie = SOURCE / "candidates" / f"{name}.fm2"
        assert digest(movie) == run["candidate_sha256"][movie.name]
        pads = [row.split("|")[2] for row in movie.read_text().splitlines() if row.startswith("|")]
        yield index, pads[BRANCH:SUPPORT]


def config():
    trials = []
    preparations = (("direct", ()), ("right", (RB,)), ("left", (LB,)))
    for (index, prefix), (name, preparation), hold, coast in product(
            prefixes(), preparations, range(29, 33), range(32)):
        launch = SUPPORT + 1 + len(preparation)
        pads = prefix + list(preparation)
        for frame in range(launch, END + 1):
            buttons = B if launch < frame <= launch + coast else RB
            if frame < launch + hold:
                buttons = buttons[:-1] + "A"
            pads.append(buttons)
        trials.append(dict(id=f"s{index}-{name}-a{hold}-b{coast}", edits=edits(pads, BRANCH)))
    footing = event("raised-footing", 16162, 16167,
                    {"0x006d": 9, "0x0086": {"min": 114, "max": 122}, "0x001d": 0,
                     "0x00ce": 96, "0x000e": 8, "0x0700": {"min": 25, "max": 40}})
    windows = ((16114, 16118), (16160, END))
    return dict(schema_version=2, branch_frame=BRANCH, end_frame=END, trials=trials,
                milestones=[footing], references={}, continuations=[],
                trace_windows=[dict(start_frame=a, end_frame=b) for a, b in windows],
                limits=dict(max_episodes=len(trials) + 1,
                            max_emulated_frames=BRANCH + (len(trials) + 2) * (END - BRANCH)))


def main():
    assert digest(MOVIE) == MOVIE_SHA256
    path = OUT / "wall.json"
    with path.open("x") as stream:
        json.dump(config(), stream, indent=2)
        stream.write("\n")
    subprocess.run([sys.executable, "scripts/try_inputs_v2.py", "--movie", str(MOVIE),
                    "--config", str(path), "--out", str(OUT / "wall-001"), "--timeout", "240"],
                   cwd=ROOT, check=True)


if __name__ == "__main__":
    main()
