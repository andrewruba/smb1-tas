#!/usr/bin/env python3
"""Define the 32-entry E028 flag-height pilot without emulator execution."""
import hashlib
import importlib.util
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
MOVIE = ROOT / "movies/reference/happylee-smb-warps-1715M.fm2"
PARENT_SHA = "66f28af696f95f642ae962829d51a4d7071ee3255cf39b277c84c6f3ff6e191b"


def build():
    assert hashlib.sha256(MOVIE.read_bytes()).hexdigest() == PARENT_SHA
    pads = [line.split("|")[2] for line in MOVIE.read_text().splitlines() if line.startswith("|")]
    trials = [dict(id="inherited-noop", edits=[])]
    for jump, hold in [(None, 0)] + [(j, h) for j in (14427, 14431, 14435, 14439, 14441, 14443) for h in (1, 4, 8, 16, 32)]:
        edits = []
        for frame in range(14426, 14475):
            mask = pads[frame - 1][:-1] + ("A" if jump is not None and jump <= frame < jump + hold else ".")
            if edits and edits[-1]["buttons"] == mask:
                edits[-1]["length"] += 1
            else:
                edits.append(dict(frame=frame, length=1, buttons=mask))
        trials.append(dict(id="no-final-jump" if jump is None else f"jump-{jump}-h{hold:02}", edits=edits))
    assert len(trials) == 32
    return dict(branch_frame=14425, end_frame=15300, trials=trials,
                target={"0x075f": 7, "0x075c": 3, "0x0770": 1, "0x0772": 3,
                        "0x000e": 8, "0x074e": 3, "0x006d": 0})


def main():
    spec = importlib.util.spec_from_file_location("h", ROOT / "scripts/try_inputs.py")
    h = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(h)
    _, lines, indices, inputs = h.read_movie(MOVIE)
    config = build()
    h.validate_config(config, inputs)
    exports = {t["id"]: hashlib.sha256(h.edited_movie(lines, indices, t)).hexdigest() for t in config["trials"]}
    assert exports["jump-14441-h32"] == exports["inherited-noop"] == PARENT_SHA
    assert len(set(exports.values())) == 31
    output = (json.dumps(config, indent=2) + "\n").encode()
    path = HERE / "flag-pilot.json"
    if path.exists():
        assert path.read_bytes() == output
    else:
        path.write_bytes(output)
    print("32 entries / 30 changed / 2 parent-input controls / 31 distinct movies")


if __name__ == "__main__":
    main()
