#!/usr/bin/env python3
"""Generate force-only approach phases and a short contact test."""
from hashlib import sha256
from itertools import product
import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
PARENT = ROOT / "movies/reference/happylee-smb-warps-1715M.fm2"
PARENT_HASH = "66f28af696f95f642ae962829d51a4d7071ee3255cf39b277c84c6f3ff6e191b"
OUT = ROOT / "local/experiments/E084/generated/pilot.json"
BRANCH, END = 16395, 16738
LEFT, IDLE, DOWN = ".L......", "........", "..D....."
CASTLE = {"0x075f": 7, "0x075c": 3, "0x0770": 1, "0x0772": 3, "0x074e": 3}
DEST = {"0x0750": 2, "0x0751": 0}


def phase_edits(stock, steps):
    frames = (*range(16463, 16463 + min(steps, 27)), *range(16396, 16396 + max(0, steps - 27)))
    pads = {}
    for frame in frames:
        pad = stock[frame - 1]
        assert pad in (IDLE, ".......A")
        pads[frame] = "R" + pad[1:]
    return pads


def edits(pads):
    return [{"frame": frame, "length": 1, "buttons": pad}
            for frame, pad in sorted(pads.items())]


def approach(stock, steps, turn):
    pads = phase_edits(stock, steps)
    if turn == "early":
        pads[16490] = LEFT
    if turn == "late":
        pads[16491] = IDLE
    pads[16548] = DOWN
    return pads


def generate(stock):
    trials = []
    for steps in range(1, 32):
        trials.append(dict(id=f"phase-{steps:02}", edits=edits(phase_edits(stock, steps))))
    for steps, turn in product(range(32), ("early", "stock", "late")):
        pads = approach(stock, steps, turn)
        trials.append(dict(id=f"phase-{steps:02}-{turn}-down", edits=edits(pads)))
    assert len(trials) == 127
    return configuration(trials)


def configuration(trials):
    assert len(trials) == len({json.dumps(row["edits"]) for row in trials})
    return dict(
        schema_version=2, branch_frame=BRANCH, end_frame=END, trials=trials,
        milestones=[
            dict(id="water_loaded", kind="diagnostic", start_frame=16490, end_frame=16560,
                 when={**CASTLE, **DEST, "0x000e": 8}),
            dict(id="water_pipe", kind="diagnostic", start_frame=16525, end_frame=16565,
                 when={**CASTLE, **DEST, "0x000e": 3, "0x006d": 13}),
            dict(id="water_ready", kind="section", start_frame=16680, end_frame=END,
                 when={**CASTLE, **DEST, "0x074e": 0, "0x000e": 8, "0x006d": 0, "0x0086": 56}),
        ],
        trace_windows=[dict(start_frame=start, end_frame=end) for start, end in (
            (16462, 16462), (16489, 16491), (16510, 16518), (16546, 16549))],
        references={}, continuations=[],
        limits=dict(max_episodes=len(trials) + 1,
                    max_emulated_frames=BRANCH + (len(trials) + 2) * (END - BRANCH)),
    )


def main():
    assert sha256(PARENT.read_bytes()).hexdigest() == PARENT_HASH
    stock = [line.split("|")[2] for line in PARENT.read_text().splitlines() if line.startswith("|")]
    config = generate(stock)
    OUT.parent.mkdir(parents=True, exist_ok=True)
    with OUT.open("x") as stream:
        stream.write(json.dumps(config, indent=2) + "\n")
    print(config["limits"])


if __name__ == "__main__":
    main()
