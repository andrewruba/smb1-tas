#!/usr/bin/env python3
"""Generate E004's final-room acceleration trials for the unchanged harness."""
import argparse
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
BASELINE_SHA256 = "66f28af696f95f642ae962829d51a4d7071ee3255cf39b277c84c6f3ff6e191b"
INITIAL = {"n": "........", "l": ".L......", "r": "R.......",
           "lr": "RL......", "rb": "R.....B.", "lrb": "RL....B."}


def compress(masks):
    edits = []
    for frame, buttons in sorted(masks.items()):
        if (edits and edits[-1]["buttons"] == buttons
                and edits[-1]["frame"] + edits[-1]["length"] == frame):
            edits[-1]["length"] += 1
        else:
            edits.append({"frame": frame, "length": 1, "buttons": buttons})
    return edits


def generate(movie, metric="axe"):
    raw = movie.read_bytes()
    if hashlib.sha256(raw).hexdigest() != BASELINE_SHA256:
        raise ValueError("E004 requires the unchanged R000 reference movie")
    if metric not in ("startup", "axe"):
        raise ValueError("metric must be startup or axe")
    pads = [line.split(b"|")[2].decode("ascii") for line in raw.splitlines()
            if line.startswith(b"|")]
    trials = [{"id": "noop", "edits": []}]
    for name, first in INITIAL.items():
        for jump in range(17590, 17595):
            for hold in (1, 2, 3):
                for boost in range(17608, 17617):
                    masks = {frame: "R......." for frame in range(17590, 17623)}
                    masks[17590] = first
                    for frame in range(jump, jump + hold):
                        masks[frame] = masks[frame][:7] + "A"
                    masks[boost - 1] = "........"
                    masks[boost] = "R.....B."
                    masks[boost + 1] = ".L......"
                    if (name, jump, hold, boost) == ("lr", 17591, 1, 17612):
                        assert all(buttons == pads[frame - 1] for frame, buttons in masks.items())
                    trials.append({"id": f"{name}-j{jump}-h{hold}-b{boost}",
                                   "edits": compress(masks)})
    assert len(trials) == 811
    config = {"branch_frame": 17589,
              "end_frame": 17624 if metric == "startup" else 17950,
              "trials": trials}
    if metric == "axe":
        # E001 calibrated this internal event at 17867; display endpoint follows.
        config["target"] = {"0x075f": 7, "0x075c": 3, "0x0770": 2, "0x0772": 0}
    return config


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--movie", type=Path,
                        default=ROOT / "movies/reference/happylee-smb-warps-1715M.fm2")
    parser.add_argument("--metric", choices=("startup", "axe"), default="axe")
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    try:
        config = generate(args.movie.expanduser(), args.metric)
        args.out.parent.mkdir(parents=True, exist_ok=True)
        with args.out.open("x") as output:
            output.write(json.dumps(config, indent=2) + "\n")
    except (ValueError, OSError) as exc:
        parser.exit(1, f"E004 config error: {exc}\n")
    print(f"Generated {len(config['trials'])} trials ({args.metric}): {args.out}")


if __name__ == "__main__":
    main()
