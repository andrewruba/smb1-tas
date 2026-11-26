#!/usr/bin/env python3
"""Prepare/check E025's exact 14-entry earlier wall-contact pilot; no emulation."""
import argparse
import hashlib
import importlib.util
import itertools
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
BASE = ROOT / "movies/reference/happylee-smb-warps-1715M.fm2"
CONTROL = ROOT / "experiments/E018-transition-gains/wall/candidates/higher-arc-near-miss.fm2"
BASE_SHA = "66f28af696f95f642ae962829d51a4d7071ee3255cf39b277c84c6f3ff6e191b"
CONTROL_SHA = "be832ddd28086a5444d3cbd5ebaf65b611d9ceedaffb9ced78929644ee4d0640"
BRANCH, END = 16070, 16420
TARGET = {"0x075f": 7, "0x075c": 3, "0x0770": 1, "0x0772": 3,
          "0x000e": 8, "0x074e": 3, "0x0750": 101, "0x0751": 12, "0x006d": 12}


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def harness():
    spec = importlib.util.spec_from_file_location("e025_wall_harness", ROOT / "scripts/try_inputs.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def compress(masks):
    edits = []
    for frame, buttons in sorted(masks.items()):
        if edits and edits[-1]["buttons"] == buttons and edits[-1]["frame"] + edits[-1]["length"] == frame:
            edits[-1]["length"] += 1
        else:
            edits.append(dict(frame=frame, length=1, buttons=buttons))
    return edits


def generate():
    h = harness()
    assert sha(BASE) == BASE_SHA and sha(CONTROL) == CONTROL_SHA
    _, lines, indices, inputs = h.read_movie(BASE)
    _, _, _, control = h.read_movie(CONTROL)
    assert len(control) == len(inputs) and control[:BRANCH] == inputs[:BRANCH]
    assert all(a[0] == b[0] and a[2] == b[2] for a, b in zip(control, inputs))
    pads = [line.split(b"|")[2].decode() for line in lines if line.startswith(b"|")]
    control_pads = [line.split(b"|")[2].decode() for line in CONTROL.read_bytes().splitlines() if line.startswith(b"|")]
    changed = {f: b for f, (a, b) in enumerate(zip(pads, control_pads), 1) if a != b}
    assert changed and min(changed) > BRANCH and max(changed) <= END
    trials = [dict(id="r000-noop", edits=[]), dict(id="higher-arc-control", edits=compress(changed))]
    assert h.edited_movie(lines, indices, trials[1]) == CONTROL.read_bytes()
    for (first, second), hold, facing in itertools.product(
            ((16073, 16131), (16074, 16132), (16075, 16133)), (24, 26), ("L", "LR")):
        # Clear every inherited A first. Clear the old second-hop directions
        # before applying the translated schedule, so overlaps cannot erase new input.
        masks = {f: pads[f - 1][:7] + "." for f in range(BRANCH + 1, 16189)}
        for f in [16134, 16157, *range(16135, 16146)]:
            masks[f] = ".." + masks[f][2:]
        for f in range(second, second + 11):
            masks[f] = "R." + masks[f][2:]
        masks[second - 1] = (".L" if facing == "L" else "RL") + masks[second - 1][2:]
        masks[second + 22] = ".L" + masks[second + 22][2:]
        for f in range(16165, 16175):
            masks[f] = "R." + masks[f][2:]
        # Independent A overlay preserves all deliberately selected L/R/B bits.
        for start, length in ((first, 32), (second, hold), (16163, 3)):
            for f in range(start, start + length):
                masks[f] = masks[f][:7] + "A"
        for f in range(16180, 16183):
            masks[f] = "R.....B."
        masks[16183] = "..D....."
        for f in range(16184, 16189):
            masks[f] = "........"
        assert all(masks[f][7] == "A" for f in range(16163, 16166))
        assert masks[16162][7] == "." and masks[16166][7] == "."
        assert masks[16165] == "R......A"
        assert masks[second - 1][:2] == (".L" if facing == "L" else "RL")
        assert masks[second + 22][:2] == ".L"
        assert all(masks[f][:2] == "R." for f in range(second, second + 11))
        # Old locations remain neutral unless occupied by the translated segment.
        assert masks[16157][:2] == ".."
        assert all(masks[f][2:7] == pads[f - 1][2:7] for f in range(BRANCH + 1, 16180))
        trials.append(dict(id=f"f{first}-j{second}-h{hold}-{facing}", edits=compress(masks)))
    config = dict(branch_frame=BRANCH, end_frame=END, target=TARGET, trials=trials)
    h.validate_config(config, inputs)
    assert len(trials) == 14
    hashes = {trial["id"]: hashlib.sha256(h.edited_movie(lines, indices, trial)).hexdigest() for trial in trials}
    assert len(set(hashes.values())) == 14
    assert hashes["r000-noop"] == BASE_SHA and hashes["higher-arc-control"] == CONTROL_SHA
    for trial in trials:
        data = h.edited_movie(lines, indices, trial)
        rows = [line.split(b"|") for line in data.splitlines() if line.startswith(b"|")]
        assert len(rows) == len(inputs)
        assert all(int(row[1]) == old[0] and h.button_mask(row[3].decode(), spaces=True) == old[2]
                   for row, old in zip(rows, inputs))
    return config, hashes


def products():
    config, hashes = generate()
    data = (json.dumps(config, indent=2) + "\n").encode()
    plan = dict(status="prepared_not_executed", explicit_entries=14, modified_entries=12,
                configured_controls=2, branch_frame=BRANCH, end_frame=END,
                parent=str(BASE.relative_to(ROOT)), parent_sha256=BASE_SHA,
                higher_arc_control=str(CONTROL.relative_to(ROOT)), higher_arc_control_sha256=CONTROL_SHA,
                config_sha256=hashlib.sha256(data).hexdigest(), candidate_sha256=hashes,
                gate="grounded at raised wall by16162; fresh accepted jump16163; Y<=71 on16168 without extra side ejection",
                target="correct next-room readiness<16354; water<16719 and calibrated finish<17868 require later verification",
                source_sha256=sha(ROOT / "external/smb1-disassembly/src/prg.asm"),
                tools_sha256={str(p.relative_to(ROOT)): sha(p) for p in (
                    Path(__file__), ROOT / "scripts/try_inputs.py", ROOT / "scripts/try_inputs.lua",
                    ROOT / "experiments/E018-transition-gains/wall/observe.py",
                    ROOT / "experiments/E018-transition-gains/wall/observe.lua")})
    return {"pilot.json": data, "plan.json": (json.dumps(plan, indent=2) + "\n").encode()}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--write", action="store_true")
    a = p.parse_args()
    for name, data in products().items():
        path = HERE / name
        if a.write:
            with path.open("xb") as f:
                f.write(data)
        else:
            assert path.read_bytes() == data, name
    print("Prepared/checked14 exact entries; both controls and all prefixes/reset/controller2 match.")


if __name__ == "__main__":
    main()
