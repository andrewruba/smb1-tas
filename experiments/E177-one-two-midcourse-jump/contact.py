#!/usr/bin/env python3
"""Generate NES controller pulses around Mario's mid-course Goomba jump."""

from itertools import groupby, product
from pathlib import Path
import json

from search import OUT, ROOT, ROOM, window


BRANCH, EDIT_END, END = 2963, 2982, 4010
BASE_MOVIE = ROOT / "movies/reference/happylee-smb-warps-1715M.fm2"
PLAY = {"0x075f": 3, "0x075c": 0, "0x0770": 1, "0x0772": 3}
PULSES = [(0, 0)] + [(first, 1) for first in range(2964, 2981)] + [
    (first, 2) for first in range(2964, 2980)
]


def controls(base, release, first, count):
    for frame in range(BRANCH + 1, EDIT_END + 1):
        original = base[frame - 1]
        right = "R" if first <= frame < first + count else original[0]
        jump = "A" if frame < release else "."
        yield right + original[1:-1] + jump


def edits(pads):
    frame = BRANCH + 1
    for buttons, block in groupby(pads):
        length = sum(1 for _ in block)
        yield dict(frame=frame, length=length, buttons=buttons)
        frame += length


def config(movie: Path):
    base = [line.split("|")[2].replace(" ", ".")
            for line in movie.read_text().splitlines() if line.startswith("|")]
    assert base[BRANCH - 1] == ".L.....A"
    assert base[BRANCH:EDIT_END] == [".......A"] * 16 + ["........", "R.......", "........"]
    trials = []
    for release, (first, count) in product(range(2974, 2983), PULSES):
        if release == 2980 and count == 0:
            continue
        pads = controls(base, release, first, count)
        trials.append(dict(id=f"a{release}-r{first}-{count}", edits=list(edits(pads))))
    assert len(trials) == 305
    events = [
        dict(id="goomba-stomp", kind="diagnostic", **window(2979, 3000),
             when={**ROOM, "0x0011": 1, "0x0018": 6, "0x0020": 4}),
        dict(id="world-four-pipe", kind="diagnostic", **window(3710, 3880),
             when={**PLAY, "0x000e": 3, "0x074e": 2, "0x0750": 34, "0x0751": 0}),
        dict(id="world-four-playable", kind="section", **window(3920, END),
             when={**PLAY, "0x000e": 8, "0x074e": 1, "0x0750": 194, "0x0751": 6}),
    ]
    return dict(schema_version=2, branch_frame=BRANCH, end_frame=END, trials=trials,
                milestones=events, references={}, continuations=[],
                trace_windows=[window(2979, 2988), window(3002, 3005), window(3150, 3150),
                               window(3548, 3557), window(3571, 3579), window(3755, 3768)],
                watches={"warp-control": "0x06d6"},
                limits=dict(max_episodes=len(trials) + 1,
                            max_emulated_frames=BRANCH + (len(trials) + 2) * (END - BRANCH)))


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "contact.json").write_text(json.dumps(config(BASE_MOVIE), indent=2) + "\n")


if __name__ == "__main__":
    main()
