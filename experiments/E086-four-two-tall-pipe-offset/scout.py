#!/usr/bin/env python3
"""Generate descending-foot attempts at the X1248 pipe."""
from hashlib import sha256
from itertools import product
import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "local/experiments/E086/generated"
PARENT = ROOT / "experiments/E042-top-clip-force-phase/direct-pipe/candidates/ordinary.fm2"
PARENT_HASH = "fd06a942ee42395cb609cf66f48dda032b913c6b01c006c2196ae5d5d1a112b7"
BRANCH, END = 7082, 7114
RIGHT, LEFT, B = "R.....B.", ".L....B.", "......B."
UNDERGROUND = {"0x075f": 3, "0x075c": 1, "0x0770": 1, "0x0772": 3, "0x000e": 8,
               "0x074e": 2, "0x0750": 47, "0x0751": 0, "0x006d": 4}


def masks(launch, hold, pulse, turn):
    pads = dict.fromkeys(range(BRANCH + 1, END + 1), RIGHT)
    for frame in range(launch - 2, launch):
        pads[frame] = LEFT
    for frame in range(launch, launch + hold):
        pads[frame] = RIGHT[:-1] + "A"
    if pulse is not None:
        pads[launch + pulse] = LEFT[:-1] + "A"
    pads[turn] = LEFT
    pads[turn + 1] = LEFT
    for frame in range(turn + 2, END + 1):
        pads[frame] = B
    return pads


def histories():
    for launch, hold, pulse, turn in product(range(7085, 7088), range(4, 9),
                                              (None, 0, 1), range(7096, 7101)):
        label = "none" if pulse is None else str(pulse)
        yield f"j{launch}-h{hold}-p{label}-l{turn}", masks(launch, hold, pulse, turn)
    for launch, hold, brake, restart, turn in product((7085, 7086), (5, 6), (1, 2, 3),
                                                      (5, 6, 7, 8), range(7097, 7101)):
        pads = masks(launch, hold, None, turn)
        for step in range(1, restart):
            pad = LEFT if step <= brake else B
            pads[launch + step] = pad[:-1] + "A" if step < hold else pad
        yield f"j{launch}-h{hold}-b{brake}-r{restart}-l{turn}", pads
    witness = masks(7086, 5, None, 7099)
    witness[7084] = B
    for frame in range(7086, 7089):
        witness[frame] = LEFT[:-1] + "A"
    witness[7100] = B
    yield "source-ranked-contact", witness


def main():
    assert sha256(PARENT.read_bytes()).hexdigest() == PARENT_HASH
    trials = []
    seen = set()
    for label, pads in histories():
        signature = tuple(pads.values())
        assert signature not in seen
        seen.add(signature)
        trials.append(dict(id=label,
                           edits=[dict(frame=frame, length=1, buttons=pad)
                                  for frame, pad in pads.items()]))
    assert len(trials) == 418
    config = dict(schema_version=2, branch_frame=BRANCH, end_frame=END, trials=trials,
                  trace_windows=[dict(start_frame=7093, end_frame=END)],
                  milestones=[dict(id="body_support", kind="diagnostic", start_frame=7093, end_frame=END,
                                   when={**UNDERGROUND, "0x001d": 0, "0x0057": 0,
                                         "0x0086": {"min": 221, "max": 248},
                                         "0x00ce": {"min": 80, "max": 112}, "0x0785": 16})],
                  continuations=[], references={},
                  limits=dict(max_episodes=len(trials) + 1,
                              max_emulated_frames=BRANCH + (len(trials) + 2) * (END - BRANCH)))
    OUT.mkdir(parents=True, exist_ok=True)
    with (OUT / "scout.json").open("x") as stream:
        stream.write(json.dumps(config, indent=2) + "\n")
    print(config["limits"])


if __name__ == "__main__":
    main()
