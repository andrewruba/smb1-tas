#!/usr/bin/env python3
"""Generate fixed departures from the first fish-room support."""
from hashlib import sha256
from itertools import groupby, product
import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "local/experiments/E083/generated"
PARENT = ROOT / "movies/reference/happylee-smb-warps-1715M.fm2"
PARENT_SHA256 = "66f28af696f95f642ae962829d51a4d7071ee3255cf39b277c84c6f3ff6e191b"
BRANCH, LAST_EDIT, END = 16354, 16423, 16738
IDLE, RIGHT, LEFT = "........", "R.......", ".L......"
B, RUN, BOTH, BOTH_RUN = "......B.", "R.....B.", "RL......", "RL....B."
CASTLE = {"0x075f": 7, "0x075c": 3, "0x0770": 1, "0x0772": 3, "0x074e": 3}
DESTINATION = {"0x0750": 2, "0x0751": 0}


def jump(pads, frame, hold, forward):
    for i in range(frame, LAST_EDIT + 1):
        pad = forward if i < frame + 17 else IDLE
        pads[i] = pad[:-1] + "A" if i < frame + hold else pad


def hop_family():
    for first, first_hold, pulse, second, hold, prep in product(
            (BOTH, RUN, BOTH_RUN), (1, 2, 3), (IDLE, RIGHT, RUN, B),
            (16377, 16379, 16381), (27, 30, 33), (LEFT, RIGHT)):
        pads = dict.fromkeys(range(BRANCH + 1, LAST_EDIT + 1), RIGHT)
        pads[BRANCH + 1] = first
        for frame in range(16356, 16356 + first_hold):
            pads[frame] = RIGHT[:-1] + "A"
        pads[16371] = pulse
        pads[second - 2] = RUN
        pads[second - 1] = prep
        jump(pads, second, hold, RIGHT)
        yield (f"hop-{first}-a{first_hold}-p{pulse}-j{second}-h{hold}-t{prep}", pads)


def ground_family():
    schedules = (("rb", RUN, None), ("lr", BOTH, None), ("lrb", BOTH_RUN, None),
                 ("alt65", BOTH, 16365), ("alt68", BOTH, 16368), ("alt71", BOTH, 16371))
    for name, first, alternate in schedules:
        before = dict.fromkeys(range(BRANCH + 1, LAST_EDIT + 1), RUN)
        before[BRANCH + 1] = first
        if alternate:
            for frame in range(alternate, LAST_EDIT + 1, 2):
                before[frame] = BOTH_RUN
        yield (f"{name}-no-a", before)
        for launch, hold, prep in product(range(16370, 16385), (25, 29, 33), (False, True)):
            pads = before.copy()
            if prep:
                pads[launch - 1] = LEFT
            jump(pads, launch, hold, RUN)
            yield (f"{name}-j{launch}-h{hold}-t{int(prep)}", pads)


def edits(pads):
    frame = BRANCH + 1
    for pad, group in groupby(pads):
        length = sum(1 for _ in group)
        yield {"frame": frame, "length": length, "buttons": pad}
        frame += length


def configuration(family, parent):
    histories = {parent}
    trials = []
    for name, inputs in family:
        pads = tuple(inputs.values())
        if pads in histories:
            continue
        histories.add(pads)
        trials.append({"id": name.replace(".", "_"), "edits": list(edits(pads))})
    milestones = [
        dict(id="water_loaded", kind="diagnostic", start_frame=16475, end_frame=16565,
             when={**CASTLE, **DESTINATION, "0x000e": 8}),
        dict(id="water_pipe", kind="diagnostic", start_frame=16520, end_frame=16568,
             when={**CASTLE, **DESTINATION, "0x000e": 3, "0x006d": 13}),
        dict(id="water_ready", kind="section", start_frame=16680, end_frame=END,
             when={**CASTLE, **DESTINATION, "0x074e": 0, "0x000e": 8, "0x006d": 0, "0x0086": 56}),
    ]
    checkpoints = (16376, 16386, 16424, 16437, 16472, 16490, 16509, 16514, 16515, 16548, 16549)
    return dict(schema_version=2, branch_frame=BRANCH, end_frame=END, trials=trials,
                milestones=milestones, continuations=[], references={},
                trace_windows=[dict(start_frame=frame, end_frame=frame) for frame in checkpoints],
                limits=dict(max_episodes=len(trials) + 1,
                            max_emulated_frames=BRANCH + (len(trials) + 2) * (END - BRANCH)))


def main():
    assert sha256(PARENT.read_bytes()).hexdigest() == PARENT_SHA256
    rows = [line.split("|")[2] for line in PARENT.read_text().splitlines() if line.startswith("|")]
    parent = tuple(rows[BRANCH:LAST_EDIT])
    OUT.mkdir(parents=True, exist_ok=True)
    for name, family in (("hop", hop_family()), ("ground", ground_family())):
        config = configuration(family, parent)
        with (OUT / f"{name}.json").open("x") as stream:
            stream.write(json.dumps(config, indent=2) + "\n")
        print(name, len(config["trials"]), config["limits"]["max_emulated_frames"])


if __name__ == "__main__":
    main()
