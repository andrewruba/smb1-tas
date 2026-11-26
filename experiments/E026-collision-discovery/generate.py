#!/usr/bin/env python3
"""Define exact E026 discovery pilots; no emulator execution."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
PARENT = ROOT / "movies/reference/happylee-smb-warps-1715M.fm2"
PARENT_SHA = "66f28af696f95f642ae962829d51a4d7071ee3255cf39b277c84c6f3ff6e191b"


def compress(masks):
    out = []
    for frame, buttons in sorted(masks.items()):
        if out and out[-1]["frame"] + out[-1]["length"] == frame and out[-1]["buttons"] == buttons:
            out[-1]["length"] += 1
        else:
            out.append(dict(frame=frame, length=1, buttons=buttons))
    return out


def build():
    assert hashlib.sha256(PARENT.read_bytes()).hexdigest() == PARENT_SHA
    pads = [line.split("|")[2] for line in PARENT.read_text().splitlines() if line.startswith("|")]
    coin = [dict(id="inherited-noop", edits=[])]
    pairs = [(None, jump) for jump in range(6767, 6772)] + [(6765, jump) for jump in range(6769, 6772)]
    for prior, jump in pairs:
        for hold in (1, 2, 4):
            for prep in ("inherit", "rb", "lrb"):
                masks = {f: pads[f - 1][:-1] + "." for f in range(6765, 6775)}
                if prep != "inherit":
                    for f in range(6765, jump):
                        masks[f] = "R.....B."
                    if prep == "lrb":
                        masks[jump - 1] = "RL....B."
                if prior is not None:
                    masks[prior] = masks[prior][:-1] + "A"
                for f in range(jump, jump + hold):
                    masks[f] = masks[f][:-1] + "A"
                coin.append(dict(id=f"prior{prior or 'none'}-j{jump}-h{hold}-{prep}", edits=compress(masks)))
    clip = [dict(id="inherited-noop", edits=[])]
    for jump in range(3560, 3563):
        for hold in (1, 2, 3, 4, 6):
            for period in (2, 3, 4):
                for phase in (0, 1):
                    masks = {f: pads[f - 1][:-1] + "." for f in range(3560, 3590)}
                    for f in range(jump, jump + hold):
                        masks[f] = masks[f][:-1] + "A"
                    for f in range(3574 + phase, 3590, period):
                        masks[f] = masks[f][:-1] + "A"
                    clip.append(dict(id=f"j{jump}-h{hold}-p{period}-phase{phase}", edits=compress(masks)))
    assert (len(coin), len(clip)) == (73, 91)
    return {
        "coin": dict(branch_frame=6764, end_frame=6843, trials=coin),
        "clip": dict(branch_frame=3559, end_frame=3635, trials=clip),
    }


def products():
    spec = importlib.util.spec_from_file_location("h", ROOT / "scripts/try_inputs.py")
    h = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(h)
    _, lines, indices, inputs = h.read_movie(PARENT)
    out = {}
    plan = dict(parent=str(PARENT.relative_to(ROOT)), parent_sha256=PARENT_SHA,
                status="defined_not_run", explicit_entries=164, initial_ceiling=192,
                conditional_followup_ceiling=512, pilots={})
    for name, config in build().items():
        h.validate_config(config, inputs)
        data = (json.dumps(config, indent=2) + "\n").encode()
        out["configs/" + name + ".json"] = data
        hashes = {trial["id"]: hashlib.sha256(h.edited_movie(lines, indices, trial)).hexdigest()
                  for trial in config["trials"]}
        assert hashes["inherited-noop"] == PARENT_SHA
        plan["pilots"][name] = dict(branch_frame=config["branch_frame"], end_frame=config["end_frame"],
            config_sha256=hashlib.sha256(data).hexdigest(), explicit_entries=len(config["trials"]),
            distinct_movies=len(set(hashes.values())), candidate_sha256=hashes)
    out["plan.json"] = (json.dumps(plan, indent=2) + "\n").encode()
    return out


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--write", action="store_true")
    a = p.parse_args()
    for name, data in products().items():
        path = HERE / name
        if a.write:
            path.parent.mkdir(parents=True, exist_ok=True)
            with path.open("xb") as stream:
                stream.write(data)
        else:
            assert path.read_bytes() == data, name
    print("E026 exact definitions verified:73 coin +91 clip =164 entries.")


if __name__ == "__main__":
    main()
