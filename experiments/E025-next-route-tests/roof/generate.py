#!/usr/bin/env python3
"""Define E025's 28 controller-only roof probes. Does not run an emulator."""
import argparse
import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
PARENT = ROOT / "experiments/E017-acceleration-physics/camera/candidates/coast-nine-frame-retimed.fm2"
PARENT_SHA = "d813704d3a11cb7390bf602802cd8e031aa4c0f646188796a4c1d7f54eb1215d"


def compress(masks):
    edits = []
    for frame, buttons in sorted(masks.items()):
        if edits and edits[-1]["frame"] + edits[-1]["length"] == frame and edits[-1]["buttons"] == buttons:
            edits[-1]["length"] += 1
        else:
            edits.append(dict(frame=frame, length=1, buttons=buttons))
    return edits


def build():
    assert hashlib.sha256(PARENT.read_bytes()).hexdigest() == PARENT_SHA
    pads = [line.split("|")[2] for line in PARENT.read_text().splitlines() if line.startswith("|")]
    trials = [dict(id="inherited-noop", edits=[])]
    for jump in range(7544, 7550):
        for hold in (1, 2, 4):
            masks = {f: "R.....B." if f < jump else ".......A" if f < jump + hold else "........"
                     for f in range(7544, 7563)}
            if (jump, hold) == (7544, 2):
                assert all(pads[f - 1] == mask for f, mask in masks.items()), "exact parent anchor"
            trials.append(dict(id=f"corner-j{jump}-h{hold}", edits=compress(masks)))
    trials.append(dict(id="no-ascent-rb", edits=compress({f: "R.....B." for f in range(7544, 7563)})))
    for left in range(7626, 7634):
        masks = {f: "R.....B." if f < left else ".L......" for f in range(7625, 7666)}
        trials.append(dict(id=f"runoff-l{left}", edits=compress(masks)))
    assert len(trials) == 28
    return dict(branch_frame=7543, end_frame=7665, trials=trials,
                target={"0x075f": 7, "0x075c": 0, "0x0770": 1, "0x0772": 3,
                        "0x000e": 8, "0x074e": 1, "0x0750": 48, "0x0751": 0})


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    config = build()
    args.out.parent.mkdir(parents=True, exist_ok=True)
    with args.out.open("x") as stream:
        stream.write(json.dumps(config, indent=2) + "\n")
    print("28 entries, branch7543/end7665; no input trials run")


if __name__ == "__main__":
    main()
