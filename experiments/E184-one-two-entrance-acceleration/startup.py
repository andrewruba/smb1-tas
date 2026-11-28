#!/usr/bin/env python3
"""Generate stock NES controller input for the first World 1-2 landing."""

import hashlib
from itertools import groupby, product
import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "local/experiments/E184"
PARENT = ROOT / "movies/reference/happylee-smb-warps-1715M.fm2"
PARENT_HASH = "66f28af696f95f642ae962829d51a4d7071ee3255cf39b277c84c6f3ff6e191b"
BRANCH, END = 2520, 2690
ACTIONS = ("........", "R.......", "R.....B.", ".L......", "RL......", "RL....B.")
ROOM = {"0x075f": 0, "0x075c": 1, "0x0770": 1, "0x0772": 3, "0x000e": 8,
        "0x00b5": 1, "0x074e": 2}


def edits(first, masks):
    for buttons, block in groupby(masks):
        length = sum(1 for _ in block)
        yield dict(frame=first, length=length, buttons=buttons)
        first += length


def window(start, end):
    return dict(start_frame=start, end_frame=end)


def config(parent):
    trials = []
    for family, first in (("early-prep", 2521), ("late-prep", 2524), ("early-jump", 2521)):
        for action_ids in product(range(len(ACTIONS)), repeat=3):
            masks = tuple(ACTIONS[index] for index in action_ids)
            if family == "early-jump":
                masks += tuple(parent[2524:2536])
            elif masks == tuple(parent[first - 1:first + 2]):
                continue
            suffix = "".join(str(index) for index in action_ids)
            trials.append(dict(id=f"{family}-{suffix}", edits=list(edits(first, masks))))
    assert len(trials) == 646
    events = [
        dict(id="running", kind="diagnostic", **window(2521, 2550), when={**ROOM, "0x0057": 40}),
        dict(id="running-256", kind="diagnostic", **window(2595, 2620),
             when={**ROOM, "0x0057": 40, "0x006d": 1}),
        dict(id="running-400", kind="diagnostic", **window(2650, 2675),
             when={**ROOM, "0x0057": 40, "0x006d": 1, "0x0086": {"min": 144, "max": 255}}),
    ]
    return dict(schema_version=2, branch_frame=BRANCH, end_frame=END, trials=trials,
                milestones=events,references={},continuations=[],
                trace_windows=[window(BRANCH, 2540), window(2600, 2604), window(2657, 2661)],
                limits=dict(max_episodes=len(trials) + 1,
                            max_emulated_frames=BRANCH + (len(trials) + 2) * (END - BRANCH)))


def main():
    data = PARENT.read_bytes()
    assert hashlib.sha256(data).hexdigest() == PARENT_HASH
    parent = [line.split("|")[2].replace(" ", ".")
              for line in data.decode().splitlines() if line.startswith("|")]
    assert tuple(parent[2520:2526]) == ("RL......", "RL......", "R.......", "RL......", "R.....B.", ".L......")
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "startup.json").write_text(json.dumps(config(parent), indent=2) + "\n")


if __name__ == "__main__":
    main()
