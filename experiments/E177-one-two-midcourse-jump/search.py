#!/usr/bin/env python3
"""Generate NES controller inputs for Mario's mid-course 1-2 jump."""

from itertools import groupby, product
import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "local/experiments/E177"
BRANCH, EDIT_END, END = 2954, 3002, 3150
RUN, LEFT, COAST = "R.....B.", ".L......", "........"
HOLDS = (1, 4, 8, 12, 14, 16, 17, 18, 20, 24, 32)
ROOM = {"0x075f": 0, "0x075c": 1, "0x0770": 1, "0x0772": 3, "0x000e": 8,
        "0x00b5": 1, "0x074e": 2}


def controller(frame, jump, hold, steering):
    if frame < jump:
        if frame == jump - 1 and steering in ("back", "recover"):
            return LEFT
        return RUN
    if frame == jump and steering in ("back", "recover"):
        direction = LEFT
    elif steering in ("run", "recover"):
        direction = RUN
    else:
        direction = COAST
    return direction[:-1] + "A" if frame < jump + hold else direction


def edits(jump, hold, steering):
    frame = BRANCH + 1
    pads = (controller(update, jump, hold, steering) for update in range(frame, EDIT_END + 1))
    for buttons, block in groupby(pads):
        length = sum(1 for _ in block)
        yield dict(frame=frame, length=length, buttons=buttons)
        frame += length


def window(start, end):
    return dict(start_frame=start, end_frame=end)


def config():
    trials = [dict(id=f"j{jump}-a{hold}-{steering}", edits=list(edits(jump, hold, steering)))
              for jump, hold, steering in product(range(2955, 2970), HOLDS,
                                                  ("coast", "run", "back", "recover"))]
    assert len(trials) == 660
    events = [dict(id="running-blocks", kind="diagnostic", **window(3000, END),
                   when={**ROOM, "0x006d": 5, "0x0086": {"min": 28, "max": 255}, "0x0057": 40})]
    return dict(schema_version=2, branch_frame=BRANCH, end_frame=END, trials=trials,
                milestones=events, references={}, continuations=[],
                trace_windows=[window(2962, 3006), window(3032, 3036), window(3100, 3100)],
                limits=dict(max_episodes=len(trials) + 1,
                            max_emulated_frames=BRANCH + (len(trials) + 2) * (END - BRANCH)))


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "screen.json").write_text(json.dumps(config(), indent=2) + "\n")


if __name__ == "__main__":
    main()
