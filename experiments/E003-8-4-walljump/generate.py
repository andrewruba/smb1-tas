#!/usr/bin/env python3
"""Generate E003's bounded raised-pipe walljump grid for the unchanged harness."""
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


def generate(movie):
    raw = movie.read_bytes()
    if hashlib.sha256(raw).hexdigest() != BASELINE_SHA256:
        raise ValueError("E003 requires the unchanged R000 reference movie")
    pads = [line.split(b"|")[2].decode("ascii") for line in raw.splitlines()
            if line.startswith(b"|")]
    trials = [{"id": "noop", "edits": []}]
    for brake in range(16153, 16161):
        for jump in range(16161, 16169):
            for hold in (1, 2):
                for lr in range(16172, 16179):
                    masks = {frame: pads[frame - 1] for frame in range(16153, 16193)}
                    # Keep the approach jump through 16159, but relocate its L brake.
                    masks[16157] = ".......A"
                    for frame in range(16164, 16185):
                        masks[frame] = "........"
                    original = masks[brake]
                    masks[brake] = original[0] + "L" + original[2:]
                    for frame in range(jump, jump + hold):
                        masks[frame] = ".......A"
                    for frame in range(jump + hold, lr):
                        masks[frame] = "R......."
                    for frame in range(lr, lr + 7):
                        masks[frame] = "RL......"
                    # Move the existing neutral-neutral-Down sequence with LR.
                    masks[lr + 9] = "..D....."
                    if (brake, jump, hold, lr) == (16157, 16164, 2, 16175):
                        assert all(buttons == pads[frame - 1] for frame, buttons in masks.items())
                    trials.append({"id": f"b{brake}-j{jump}-h{hold}-r{lr}",
                                   "edits": compress(masks)})
    assert len(trials) == 897
    return {
        "branch_frame": 16130,
        "end_frame": 16400,
        # Destination fields load before pipe entry; require the next room's X page too.
        "target": {"0x075f": 7, "0x075c": 3, "0x0770": 1,
                   "0x0772": 3, "0x000e": 8, "0x074e": 3,
                   "0x0750": 101, "0x0751": 12, "0x006d": 12},
        "trials": trials,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--movie", type=Path,
                        default=ROOT / "movies/reference/happylee-smb-warps-1715M.fm2")
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    try:
        config = generate(args.movie.expanduser())
        args.out.parent.mkdir(parents=True, exist_ok=True)
        with args.out.open("x") as output:
            output.write(json.dumps(config, indent=2) + "\n")
    except (ValueError, OSError) as exc:
        parser.exit(1, f"E003 config error: {exc}\n")
    print(f"Generated {len(config['trials'])} trials: {args.out}")


if __name__ == "__main__":
    main()
