#!/usr/bin/env python3
"""Generate E002's fixed 421-trial grid; this does not run an emulator."""
import argparse
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
BASELINE_SHA256 = "66f28af696f95f642ae962829d51a4d7071ee3255cf39b277c84c6f3ff6e191b"


def compress(masks):
    """Combine adjacent, equal masks into nonoverlapping whole-pad edits."""
    edits = []
    for frame, buttons in sorted(masks.items()):
        if (edits and edits[-1]["buttons"] == buttons
                and edits[-1]["frame"] + edits[-1]["length"] == frame):
            edits[-1]["length"] += 1
        else:
            edits.append({"frame": frame, "length": 1, "buttons": buttons})
    return edits


def generate(movie, down_window="wide"):
    raw = movie.read_bytes()
    if hashlib.sha256(raw).hexdigest() != BASELINE_SHA256:
        raise ValueError("E002's frame windows require the unchanged R000 reference movie")
    pads = [line.split(b"|")[2].decode("ascii") for line in raw.splitlines()
            if line.startswith(b"|")]
    trials = [{"id": "noop", "edits": []}]
    for brake in range(16485, 16497):
        for pulse in range(16498, 16506):
            for jump in range(16500, 16507):
                if pulse >= jump:
                    continue
                masks = {}
                for frame in range(16483, 16521):
                    buttons = "........" if frame < brake else ".L......"
                    if frame == pulse:
                        buttons = "RL......"
                    if jump <= frame < jump + 5:
                        buttons = ".L.....A"
                    masks[frame] = buttons
                # Permit early entry while retaining the original return-hop
                # movement. A correct underwater destination remains required.
                for frame in (range(16540, 16561) if down_window == "wide" else []):
                    original = pads[frame - 1]
                    masks[frame] = original[:2] + "D" + original[3:]
                trials.append({"id": f"b{brake}-p{pulse}-j{jump}",
                               "edits": compress(masks)})
    assert len(trials) == 421
    return {
        "branch_frame": 16460,
        "end_frame": 16800,
        # E001 measured this post-frame state at 16719; control begins next frame.
        "target": {"0x075f": 7, "0x075c": 3, "0x0770": 1,
                   "0x0772": 3, "0x074e": 0, "0x000e": 8,
                   "0x0750": 2, "0x0751": 0},
        "trials": trials,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--movie", type=Path,
                        default=ROOT / "movies/reference/happylee-smb-warps-1715M.fm2")
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--down-window", choices=("wide", "original"), default="wide")
    args = parser.parse_args()
    try:
        config = generate(args.movie.expanduser(), args.down_window)
        args.out.parent.mkdir(parents=True, exist_ok=True)
        with args.out.open("x") as output:
            output.write(json.dumps(config, indent=2) + "\n")
    except (ValueError, OSError) as exc:
        parser.exit(1, f"E002 config error: {exc}\n")
    print(f"Generated {len(config['trials'])} trials: {args.out}")


if __name__ == "__main__":
    main()
