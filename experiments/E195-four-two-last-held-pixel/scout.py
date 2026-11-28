#!/usr/bin/env python3
"""Generate two fixed steering screens from E130's low brick passage."""

from hashlib import sha256
from itertools import groupby, product
import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "local/experiments/E195"
PARENT = ROOT / "experiments/E130-four-two-shelf-descent/candidates/earlier-thin-strip.fm2"
PARENT_SHA = "8f7383ad1a6bfaf27d02fb0dfaa5644dec7c782ae02233d9712ee326f802aa60"
WINDOWS = {"side": 6944, "floor": 6959}
DIRECTIONS = ("......B.", ".L....B.", "R.....B.", "RL....B.")
END = 6982
LATE_POSITION = dict(
    id="late-position", kind="diagnostic", start_frame=END, end_frame=END,
    when={"0x075f": 3, "0x075c": 1, "0x000e": 8, "0x006d": 3, "0x0086": {"min": 143, "max": 255}},
)


def edits(first, masks):
    frame = first
    for buttons, sequence in groupby(masks):
        length = sum(1 for _ in sequence)
        yield dict(frame=frame, length=length, buttons=buttons)
        frame += length


def window(first, last):
    return dict(start_frame=first, end_frame=last)


def configs():
    raw = PARENT.read_bytes()
    assert sha256(raw).hexdigest() == PARENT_SHA
    source = [line.split("|")[2] for line in raw.decode().splitlines() if line.startswith("|")]
    total_advances = 0
    for name, first in WINDOWS.items():
        inherited = tuple(source[first - 1:first + 4])
        assert all(mask in DIRECTIONS for mask in inherited)
        trials = []
        for indices in product(range(len(DIRECTIONS)), repeat=5):
            masks = tuple(DIRECTIONS[index] for index in indices)
            if masks != inherited:
                name_suffix = "".join(map(str, indices))
                trials.append(dict(id=f"directions-{name_suffix}", edits=list(edits(first, masks))))
        assert len(trials) == 1023
        branch = first - 1
        traces = [window(branch, 6965)] if name == "floor" else [window(branch, 6950), window(6958, 6965)]
        traces.append(window(END, END))
        for group, start in enumerate((0, 512)):
            selected = trials[start:start + 512]
            advances = branch + (len(selected) + 2) * (END - branch)
            total_advances += advances
            yield f"{name}-{group}", dict(
                schema_version=2, branch_frame=branch, end_frame=END,
                trials=selected, milestones=[LATE_POSITION], references={}, continuations=[],
                trace_windows=traces,
                limits=dict(max_episodes=len(selected) + 1, max_emulated_frames=advances),
            )
    assert total_advances == 92503


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    for name, config in configs():
        path = OUT / f"{name}.json"
        path.write_text(json.dumps(config, indent=2) + "\n")
