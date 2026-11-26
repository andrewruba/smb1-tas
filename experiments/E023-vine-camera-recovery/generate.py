#!/usr/bin/env python3
"""Generate E023's declared finite height and lift-recovery input families."""
import argparse
import json
from pathlib import Path


def edits_from_masks(branch, masks):
    edits = []
    for offset, mask in enumerate(masks, 1):
        if edits and edits[-1]["buttons"] == mask:
            edits[-1]["length"] += 1
        else:
            edits.append({"frame": branch + offset, "length": 1, "buttons": mask})
    return edits


def build(family):
    trials = [{"id": "inherited-noop", "edits": []}]
    if family == "height":
        branch, end = 7556, 7716
        preparations = [("neutral", 1, "........")]
        preparations += [("up", n, "...U....") for n in range(1, 17)]
        preparations += [("down", n, "..D.....") for n in range(1, 13)]
        for wait in (0, 8, 24):
            for direction, length, mask in preparations:
                for trigger, buttons in (("lr", "RL......"), ("lrud", "RLDU....")):
                    masks = ["........"] * (end - branch)
                    masks[wait:wait + length] = [mask] * length
                    masks[wait + length] = buttons
                    trials.append({"id": f"w{wait}-{direction}{length}-{trigger}",
                                   "edits": edits_from_masks(branch, masks)})
        assert len(trials) == 175
    elif family in ("lift", "early", "middle", "high"):
        branch = {"lift": 7581, "early": 7559, "middle": 7566, "high": 7574}[family]
        end = branch + 320
        for delay in range(0, 41, 4):
            for jump in range(16, 65, 4):
                for hold in (8, 24, 40):
                    for label, horizontal in (("r", "R......."), ("rb", "R.....B.")):
                        masks = []
                        for offset in range(1, end - branch + 1):
                            buttons = horizontal if offset > delay else "........"
                            if jump <= offset < jump + hold:
                                buttons = buttons[:-1] + "A"
                            masks.append(buttons)
                        trials.append({"id": f"d{delay}-j{jump}-h{hold}-{label}",
                                       "edits": edits_from_masks(branch, masks)})
        assert len(trials) == 859
    else:
        raise ValueError(family)
    return {"branch_frame": branch, "end_frame": end, "trials": trials}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("family", choices=("height", "lift", "early", "middle", "high"))
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    config = build(args.family)
    args.out.parent.mkdir(parents=True, exist_ok=True)
    with args.out.open("x") as output:
        output.write(json.dumps(config, indent=2) + "\n")
    print(f"{args.family}: {len(config['trials'])} entries, {config['branch_frame']}–{config['end_frame']}")


if __name__ == "__main__":
    main()
