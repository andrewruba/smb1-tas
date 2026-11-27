#!/usr/bin/env python3
"""Run single and chained wall rebounds from three recorded 1-2 positions."""
import argparse
from hashlib import sha256
from itertools import groupby, product
import json
from pathlib import Path
import subprocess
import sys


ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "local/experiments/E087"
END = 3635
NEUTRAL, RIGHT, LEFT, BOTH, RUN = "........", "R.......", ".L......", "RL......", "R.....B."
FIRST_MASKS = {"a": NEUTRAL, "r": RIGHT, "l": LEFT, "lr": BOTH}
SEEDS = {
    "early": (
        3571, "seam", "seam-3548-15-3563-3-3582",
        "584e2b73ed5354f9a43ffbeb0cc03f24e74fd02a8fed281bdd598ace76940acc",
    ),
    "middle": (
        3575, "rebound", "one-3547-19-3582-5",
        "4a4cdce83d4943781f09d3ff0cfa6c28366bca48ae08454e7ed7e12bde2ae50e",
    ),
    "stock-clock": (
        3578, "rebound", "one-3549-20-3582-5",
        "72eccc44aa76972c7a0a2abb82d2065ee44e262aa2101b7a31c1cdb1694b036b",
    ),
}
PLAY = {"0x075f": 0, "0x075c": 1, "0x0770": 1, "0x0772": 3,
        "0x000e": 8, "0x00b5": 1, "0x074e": 2, "0x006d": 10}


def edit_rows(branch, first, mask, hold, coast_end):
    pads = {frame: NEUTRAL if frame < coast_end else RUN for frame in range(branch + 1, END + 1)}
    pads[first] = mask[:-1] + "A"
    for frame in range(first + 1, first + hold):
        pads[frame] = ".......A"
    return pads


def encode(pads):
    for mask, group in groupby(pads, key=pads.__getitem__):
        frames = list(group)
        yield dict(frame=frames[0], length=len(frames), buttons=mask)


def cases(branch):
    starts = range(branch + 1, branch + 5)
    for first, (label, mask), hold, gap, lr_length in product(
            starts, FIRST_MASKS.items(), (1, 2, 4), range(3, 8), (2, 4)):
        if gap <= hold:
            continue
        second = first + gap
        pads = edit_rows(branch, first, mask, hold, second + 3 + lr_length)
        pads[second] = ".......A"
        for frame in range(second + 3, second + 3 + lr_length):
            pads[frame] = BOTH
        yield f"two-{first}-{label}-h{hold}-g{gap}-lr{lr_length}", pads
    for first, (label, mask), hold, coast in product(
            starts, FIRST_MASKS.items(), (4, 6, 8, 12), (1, 5)):
        pads = edit_rows(branch, first, mask, hold, first + hold + coast)
        yield f"one-{first}-{label}-h{hold}-c{coast}", pads


def plan(branch):
    histories = list(cases(branch))
    assert len(histories) == len({tuple(pads.values()) for _, pads in histories}) == 544
    trials = [dict(id=label, edits=list(encode(pads))) for label, pads in histories]
    exit_area = {**PLAY, "0x0086": {"min": 128, "max": 255}}
    return dict(
        schema_version=2, branch_frame=branch, end_frame=END, trials=trials,
        milestones=[
            dict(id="exit_crossing", kind="diagnostic", start_frame=branch + 1,
                 end_frame=END, when=exit_area),
            dict(id="running_exit", kind="diagnostic", start_frame=branch + 1,
                 end_frame=END, when={**exit_area, "0x0057": 40}),
        ],
        trace_windows=[dict(start_frame=max(branch + 1, first), end_frame=last)
                       for first, last in ((3572, 3595), (3610, 3610), (END, END))],
        references={}, continuations=[],
        limits=dict(max_episodes=len(trials) + 1,
                    max_emulated_frames=branch + (len(trials) + 2) * (END - branch)),
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--run", choices=SEEDS)
    args = parser.parse_args()
    (OUT / "generated").mkdir(parents=True, exist_ok=True)
    for key, (branch, family, name, expected) in SEEDS.items():
        movie = ROOT / f"local/experiments/E075/{family}-001/candidates/{name}.fm2"
        assert sha256(movie.read_bytes()).hexdigest() == expected
        config = OUT / "generated" / f"{key}.json"
        expected_config = json.dumps(plan(branch), indent=2) + "\n"
        if args.run == key:
            assert config.read_text() == expected_config
            subprocess.run([
                sys.executable, "scripts/try_inputs_v2.py", "--movie", str(movie),
                "--config", str(config), "--out", str(OUT / f"{key}-001"), "--timeout", "240",
            ], cwd=ROOT, check=True)
        elif args.run is None:
            with config.open("x") as stream:
                stream.write(expected_config)


if __name__ == "__main__":
    main()
