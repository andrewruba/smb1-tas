#!/usr/bin/env python3
"""Generate E024's declared controller-only finite input families."""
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
    assert family == "wait"
    branch, end = 7736, 8408
    trials = [{"id": "inherited-noop", "edits": []}]
    for wait in range(549):
        masks = ["........"] * (end - branch)
        masks[wait] = "RL......"
        trials.append({"id": f"w{wait:03d}", "edits": edits_from_masks(branch, masks)})
    assert len(trials) == 550
    return {"branch_frame": branch, "end_frame": end, "trials": trials}


def main():
    p = argparse.ArgumentParser()
    p.add_argument("family", choices=("wait",))
    p.add_argument("--out", type=Path, required=True)
    a = p.parse_args()
    c = build(a.family)
    a.out.parent.mkdir(parents=True, exist_ok=True)
    with a.out.open("x") as f:
        f.write(json.dumps(c, indent=2) + "\n")
    print(f"{a.family}: {len(c['trials'])} entries, {c['branch_frame']}–{c['end_frame']}")


if __name__ == "__main__":
    main()
