#!/usr/bin/env python3
"""Check earlier jumps into the stock NES 4-2 wall corner."""

from hashlib import file_digest
from itertools import groupby, product
import json
from pathlib import Path
import subprocess
import sys


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
OUT = ROOT / "local/experiments/E137"
E122 = ROOT / "experiments/E122-four-two-facing-clip-exit/candidates"
MOVIE = E122 / "phase3-approach.fm2"
WIDER = E122 / "wider-approach.fm2"
MOVIE_SHA = "342e374c143dfa8c57dd7c23220b49261f54c5f84de87c5a64f53d03964cd50c"
WIDER_SHA = "04c0675cf256eea27f2bae0f416cf8427ef5d6005ffbdfe5186c6653a8d103bd"
BRANCH, END = 6752, 6843
DIR = {"N": "......B.", "L": ".L....B.", "R": "R.....B."}
AREA = {"0x075f": 3, "0x075c": 1, "0x0770": 1, "0x0772": 3,
        "0x074e": 2, "0x000e": 8, "0x00b5": 1}
START = {
    6770: (6770, "RRRRRRRRRRRRRRRNN"),
    6771: (6771, "RRRRRRRRRLLLRRRRR"),
    6772: (6772, "NNNNLLLNNLRRRRRNN"),
}


def digest(path):
    with path.open("rb") as stream:
        return file_digest(stream, "sha256").hexdigest()


def movie_pads(path):
    return [row.split("|")[2] for row in path.read_text().splitlines() if row.startswith("|")]


def spans(inputs):
    result, frame = [], BRANCH + 1
    for pad, group in groupby(inputs):
        length = sum(1 for _ in group)
        result.append(dict(frame=frame, length=length, buttons=pad))
        frame += length
    return result


def schedule(launch, hold, original, wider, variation=None):
    pads = original.copy()
    def set_pad(frame, pad):
        pads[frame - 1] = pad
    if launch == 6770:
        for frame in (6753, 6754, 6763, 6764, 6765, 6766):
            value = pads[frame - 1]
            assert value[0] == "R"
            set_pad(frame, "." + value[1:])
    set_pad(launch - 1, DIR["L"])
    first, pattern = START[launch]
    choices = dict(enumerate(pattern, first))
    contact = first + len(pattern) - 1
    if variation:
        middle, tail = variation
        choices.update(zip(range(6779, 6782), middle, strict=True))
        choices.update(zip((contact - 1, contact), tail, strict=True))
    for frame in range(first, contact + 1):
        pad = DIR[choices[frame]]
        if frame < launch + hold:
            pad = pad[:-1] + "A"
        set_pad(frame, pad)
    for frame in range(contact + 1, contact + 3):
        set_pad(frame, DIR["L"])
    for frame in range(contact + 3, contact + 8):
        set_pad(frame, DIR["N"])
    set_pad(contact + 8, "RL....B.")
    set_pad(contact + 9, "......BA")
    shift = 6773 - launch
    for frame in range(contact + 10, END + 1):
        set_pad(frame, wider[frame + shift - 1])
    return tuple(pads[BRANCH:END])


def config():
    assert digest(MOVIE) == MOVIE_SHA and digest(WIDER) == WIDER_SHA
    a, b = map(movie_pads, (MOVIE, WIDER))
    distinct = {schedule(launch, 11, a, b): f"exact-{launch}" for launch in START}
    for launch, hold in product((6771, 6772), (10, 11, 12)):
        for middle, tail in product(product("NLR", repeat=3), product("NR", repeat=2)):
            inputs = schedule(launch, hold, a, b, (middle, tail))
            distinct.setdefault(inputs, f"j{launch}-h{hold}-{''.join(middle)}-{''.join(tail)}")
    assert len(distinct) == 649
    trials = [dict(id=label, edits=spans(pads)) for pads, label in distinct.items()]
    events = [
        dict(id="lower", kind="diagnostic", start_frame=6788, end_frame=6801,
             when={**AREA, "0x00ce": 128, "0x001d": 0, "0x006d": 1,
                   "0x0086": {"min": 216, "max": 233}}),
        dict(id="upper", kind="diagnostic", start_frame=6804, end_frame=6843,
             when={**AREA, "0x00ce": 112, "0x001d": 0}),
        dict(id="running", kind="diagnostic", start_frame=END, end_frame=END,
             when={**AREA, "0x0057": 40}),
    ]
    return dict(schema_version=2, branch_frame=BRANCH, end_frame=END, trials=trials,
                milestones=events, references={}, continuations=[],
                trace_windows=[dict(start_frame=6779, end_frame=6801),
                               dict(start_frame=6808, end_frame=6815),
                               dict(start_frame=6843, end_frame=END)],
                limits=dict(max_episodes=len(trials) + 1,
                            max_emulated_frames=BRANCH + (len(trials) + 2) * (END - BRANCH)))


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    path = OUT / "corner.json"
    with path.open("x") as stream:
        json.dump(config(), stream, indent=2)
        stream.write("\n")
    subprocess.run([sys.executable, "scripts/try_inputs_v2.py", "--movie", str(MOVIE),
                    "--config", str(path), "--out", str(OUT / "corner-001"), "--timeout", "180"],
                   cwd=ROOT, check=True)


if __name__ == "__main__":
    main()
