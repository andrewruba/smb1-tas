#!/usr/bin/env python3
"""Generate matched E005 Down-only / overlay pulse trials; shared harness unchanged."""
import argparse
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
BASELINE_SHA256 = "66f28af696f95f642ae962829d51a4d7071ee3255cf39b277c84c6f3ff6e191b"


def compress(masks):
    edits = []
    for frame, buttons in sorted(masks.items()):
        if (edits and edits[-1]["buttons"] == buttons
                and edits[-1]["frame"] + edits[-1]["length"] == frame):
            edits[-1]["length"] += 1
        else:
            edits.append({"frame": frame, "length": 1, "buttons": buttons})
    return edits


def generate(movie, arm="down-only"):
    raw = movie.read_bytes()
    if hashlib.sha256(raw).hexdigest() != BASELINE_SHA256:
        raise ValueError("E005 requires the unchanged R000 reference movie")
    if arm not in ("down-only", "overlay"):
        raise ValueError("Unknown arm")
    pads = [line.split(b"|")[2].decode("ascii") for line in raw.splitlines()
            if line.startswith(b"|")]
    assert pads[16549 - 1] == "..D....."
    trials = [{"id": "noop", "edits": []},
              {"id": "no-down", "edits": [{"frame": 16549, "length": 1,
                                            "buttons": "........"}]}]
    for start in range(16540, 16561):
        for length in range(1, 22):
            # Remove the original pulse so each trial has only the specified one.
            masks = {16549: "........"}
            for frame in range(start, start + length):
                original = pads[frame - 1]
                masks[frame] = ("..D....." if arm == "down-only"
                                else original[:2] + "D" + original[3:])
            if (start, length) == (16549, 1):
                assert all(buttons == pads[frame - 1] for frame, buttons in masks.items())
            trials.append({"id": f"p{start}-n{length}", "edits": compress(masks)})
    assert len(trials) == 443
    return {"branch_frame": 16530, "end_frame": 16800,
            "target": {"0x075f": 7, "0x075c": 3, "0x0770": 1,
                       "0x0772": 3, "0x000e": 8, "0x074e": 0,
                       "0x0750": 2, "0x0751": 0},
            "trials": trials}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--movie", type=Path,
                        default=ROOT / "movies/reference/happylee-smb-warps-1715M.fm2")
    parser.add_argument("--arm", choices=("down-only", "overlay"), default="down-only")
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    try:
        config = generate(args.movie.expanduser(), args.arm)
        args.out.parent.mkdir(parents=True, exist_ok=True)
        with args.out.open("x") as output:
            output.write(json.dumps(config, indent=2) + "\n")
    except (ValueError, OSError) as exc:
        parser.exit(1, f"E005 config error: {exc}\n")
    print(f"Generated {len(config['trials'])} trials ({args.arm}): {args.out}")


if __name__ == "__main__":
    main()
