#!/usr/bin/env python3
"""Generate the declared E022 finite controller family; no emulator execution."""
import argparse
import json
from pathlib import Path

BRANCHES = {"facing3-low": 7499, "facing0-low": 7503}
RECOVERY = {
    "neutral": "........", "right": "R.......", "run": "R.....B.",
    "jump": "R......A", "run-jump": "R.....BA", "up": "...U....",
}


def build(parent, branch=None):
    branch = BRANCHES[parent] if branch is None else branch
    end = branch + 512
    trials = [{"id": "inherited-noop", "edits": []}]
    for bits in range(64):
        mask = "".join(c if bits & (1 << i) else "." for i, c in enumerate("RLDU"))
        mask += ".." + ("B" if bits & 16 else ".") + ("A" if bits & 32 else ".")
        trials.append({"id": f"hold-{bits:02d}", "edits": [
            {"frame": branch + 1, "length": 512, "buttons": mask}]})
    for name, recovery in RECOVERY.items():
        for pulse in (1, 2, 4, 8):
            for gap in (1, 2, 4, 8, 16, 32):
                edits = []
                frame = branch + 1
                while frame <= end:
                    for duration, mask in ((pulse, "RL......"), (gap, recovery)):
                        if frame > end:
                            break
                        length = min(duration, end - frame + 1)
                        edits.append({"frame": frame, "length": length, "buttons": mask})
                        frame += length
                trials.append({"id": f"pulse-{pulse}-gap-{gap}-{name}", "edits": edits})
    assert len(trials) == 209
    return {"branch_frame": branch, "end_frame": end, "trials": trials}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("parent", choices=[*BRANCHES, "camera-step"])
    parser.add_argument("--branch", type=int)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    if (args.parent == "camera-step") != (args.branch is not None):
        parser.error("--branch is required only for camera-step")
    config = build(args.parent, args.branch)
    args.out.parent.mkdir(parents=True, exist_ok=True)
    with args.out.open("x") as output:
        output.write(json.dumps(config, indent=2) + "\n")
    print(f"{args.parent}: {len(config['trials'])} entries through {config['end_frame']}")


if __name__ == "__main__":
    main()
