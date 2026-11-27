#!/usr/bin/env python3
"""Test grounded and airborne exits from the two observed pipe contacts."""
from hashlib import sha256
from itertools import groupby, product
import json

from scout import B, LEFT, OUT, RIGHT, ROOT, UNDERGROUND


SEEDS = {
    "inside": (7104, "source-ranked-contact",
               "33c011310b980690a8f42c9f29916a510d5eb6cc69ebba072dc6fd31d685cb77"),
    "west": (7103, "j7085-h5-pnone-l7098",
             "681b0f12fa0ecac53f994fedff60b65ba56550e64ce3e997374907fc83291501"),
}
END = 7165
BOTH, NEUTRAL = "RL....B.", "........"


def encode(pads):
    for _, group in groupby(pads, key=pads.__getitem__):
        frames = list(group)
        yield dict(frame=frames[0], length=len(frames), buttons=pads[frames[0]])


def schedule(branch, depart):
    return {frame: B if frame < depart else RIGHT for frame in range(branch + 1, END + 1)}


def make_config(branch):
    trials = []
    first = range(branch + 1, 7118)
    for depart, hold, (label, takeoff) in product(first, (1, 4, 7, 10, 14, 20, 26),
                                                (("right", RIGHT), ("a", NEUTRAL),
                                                 ("left", LEFT), ("both", BOTH))):
        pads = schedule(branch, depart)
        for frame in range(depart, depart + hold):
            pads[frame] = RIGHT[:-1] + "A"
        pads[depart] = takeoff[:-1] + "A"
        trials.append(dict(id=f"jump{depart}-h{hold}-{label}", edits=list(encode(pads))))
    for depart, prep in product(first, ("run", "both", "alternate")):
        pads = schedule(branch, depart)
        if prep == "both":
            pads[depart] = BOTH
        if prep == "alternate":
            for frame in range(depart, depart + 14, 2):
                pads[frame] = BOTH
        trials.append(dict(id=f"ground{depart}-{prep}", edits=list(encode(pads))))
    assert len(trials) == len({json.dumps(trial["edits"]) for trial in trials})
    active = {**UNDERGROUND, "0x006d": 5}
    return dict(
        schema_version=2, branch_frame=branch, end_frame=END, trials=trials, continuations=[], references={},
        milestones=[
            dict(id="far_step", kind="diagnostic", start_frame=7111, end_frame=END,
                 when={**active, "0x0086": {"min": 0, "max": 31}, "0x001d": 0, "0x00ce": 112}),
            dict(id="source_mouth", kind="diagnostic", start_frame=7127, end_frame=END,
                 when={**active, "0x0086": {"min": 68, "max": 76}, "0x001d": 0, "0x00ce": 128}),
            dict(id="source_approach", kind="diagnostic", start_frame=7127, end_frame=END,
                 when={**active, "0x0086": {"min": 68, "max": 76},
                       "0x00ce": {"min": 124, "max": 132}}),
        ],
        trace_windows=[dict(start_frame=start, end_frame=end) for start, end in (
            (7110, 7115), (7120, 7126), (7138, 7143), (7157, 7164))],
        limits=dict(max_episodes=len(trials) + 1,
                    max_emulated_frames=branch + (len(trials) + 2) * (END - branch)),
    )


def main():
    for key, (branch, name, digest) in SEEDS.items():
        parent = ROOT / f"local/experiments/E086/scout-001/candidates/{name}.fm2"
        assert sha256(parent.read_bytes()).hexdigest() == digest
        config = make_config(branch)
        with (OUT / f"recover-{key}.json").open("x") as stream:
            stream.write(json.dumps(config, indent=2) + "\n")
        print(key, len(config["trials"]), config["limits"]["max_emulated_frames"])


if __name__ == "__main__":
    main()
