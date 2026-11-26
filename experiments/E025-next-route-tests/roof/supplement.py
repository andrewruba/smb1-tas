#!/usr/bin/env python3
"""Prepare four last-ground roof-brake entries; no emulator execution."""
import argparse
import csv
import hashlib
import importlib.util
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
LOCAL = ROOT / "local/experiments/E025"
PARENT = ROOT / "experiments/E017-acceleration-physics/camera/candidates/coast-nine-frame-retimed.fm2"
PARENT_SHA = "d813704d3a11cb7390bf602802cd8e031aa4c0f646188796a4c1d7f54eb1215d"


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def module(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    value = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(value)
    return value


def build():
    h = module("e025_roof_supplement_harness", ROOT / "scripts/try_inputs.py")
    assert sha(PARENT) == PARENT_SHA
    _, lines, indices, inputs = h.read_movie(PARENT)
    trials = [dict(id="inherited-noop", edits=[])]
    hashes = {}
    prior = LOCAL / "roof-probe-001/candidates/runoff-l7630.fm2"
    _, _, _, prior_inputs = h.read_movie(prior)
    for gap in (1, 2, 3):
        masks = {f: "R.....B." if f < 7628 else "RL......" if f == 7628 else
                 ".L......" if f >= 7628 + gap else "........" for f in range(7625, 7666)}
        edits = []
        for frame, buttons in masks.items():
            if edits and edits[-1]["buttons"] == buttons:
                edits[-1]["length"] += 1
            else:
                edits.append(dict(frame=frame, length=1, buttons=buttons))
        trial = dict(id=f"lastground-lr7628-g{gap}", edits=edits)
        data = h.edited_movie(lines, indices, trial)
        replay = [line.split(b"|") for line in data.splitlines() if line.startswith(b"|")]
        assert all(h.button_mask(row[2].decode(), spaces=True) == prior_inputs[i][1]
                   for i, row in enumerate(replay[:7627]))
        assert all(int(row[1]) == old[0] and h.button_mask(row[3].decode(), spaces=True) == old[2]
                   for row, old in zip(replay, inputs))
        assert len(replay) == len(inputs)
        assert all(masks[f][7] == "." for f in masks)
        trials.append(trial)
    config = dict(branch_frame=7624, end_frame=7665, trials=trials,
        target={"0x075f": 7, "0x075c": 0, "0x0770": 1, "0x0772": 3,
                "0x000e": 8, "0x074e": 1, "0x0750": 48, "0x0751": 0})
    h.validate_config(config, inputs)
    for trial in trials:
        hashes[trial["id"]] = hashlib.sha256(h.edited_movie(lines, indices, trial)).hexdigest()
    assert len(trials) == len(set(hashes.values())) == 4
    assert hashes["inherited-noop"] == PARENT_SHA
    return config, hashes


def products():
    config, hashes = build()
    data = (json.dumps(config, indent=2) + "\n").encode()
    maps = {}
    branch = None
    for engine in ("native", "fceux"):
        directory = LOCAL / ("roof-map-" + engine + "-001")
        m = json.loads((directory / "observation.json").read_text())
        assert m["status"] == "complete" and m["hashes"]["movie"] == PARENT_SHA
        assert sha(directory / "trace.csv") == m["output_sha256"]["trace.csv"]
        with (directory / "trace.csv").open() as stream:
            row = next(r for r in csv.DictReader(stream) if r["frame"] == "7624")
        raw = bytes.fromhex(row["ram_hex"])
        assert len(raw) == 2048
        if branch is not None:
            assert raw == branch
        branch = raw
        maps[engine] = dict(manifest_sha256=sha(directory / "observation.json"), trace_sha256=sha(directory / "trace.csv"))
    previous = LOCAL / "roof-probe-001-observed"
    observed = json.loads((previous / "observation.json").read_text())
    assert sha(previous / "checkpoints.csv") == observed["outputs_sha256"]["checkpoints.csv"]
    with (previous / "checkpoints.csv").open() as stream:
        before_lr = next(r for r in csv.DictReader(stream) if r["trial_id"] == "runoff-l7630" and r["frame"] == "7627")
    assert (before_lr["state"], before_lr["y"], before_lr["speed"], before_lr["force"], before_lr["facing"], before_lr["collision"]) == ("0", "32", "40", "28", "1", "255")
    assert (int(before_lr["xpage"]) * 256 + int(before_lr["x"]) + int(before_lr["xsub"]) / 256) == 954.5625
    fields = {name: branch[address] for name, address in dict(world=0x75f, level=0x75c, mode=0x770,
              task=0x772, engine=0xe, state=0x1d, x_page=0x6d, x=0x86, x_sub=0x400, speed=0x57,
              force=0x705, facing=0x33, moving=0x45, y=0xce, y_high=0xb5, camera_page=0x71a,
              camera_x=0x71c, pointer=0x750, entrance=0x751, warp_control=0x6d6, interval=0x77f).items()}
    plan = dict(status="prepared_not_executed", explicit_entries=4, changed_entries=3, controls=1,
        prior_roof_entries=28, combined_initial_roof_entries=32, parent=str(PARENT.relative_to(ROOT)), parent_sha256=PARENT_SHA,
        branch_frame=7624, end_frame=7665, config_sha256=hashlib.sha256(data).hexdigest(),
        generator_sha256=sha(Path(__file__)), candidates_sha256=hashes, branch_fields=fields,
        branch_ram_sha256=hashlib.sha256(branch).hexdigest(), branch_independent_maps=maps,
        ram_scope="Diagnostic2KiB CPU RAM, not a complete emulator state; parent movie plus frame reproduce the branch, and the harness restores full savestates.",
        last_grounded_before_lr=dict(source_trial="runoff-l7630", movie_sha256=sha(LOCAL / "roof-probe-001/candidates/runoff-l7630.fm2"),
                                     observer_manifest_sha256=sha(previous / "observation.json"), fields=before_lr),
        source_sha256=sha(ROOT / "external/smb1-disassembly/src/prg.asm"),
        harness_sha256={name: sha(ROOT / "scripts" / name) for name in ("try_inputs.py", "try_inputs.lua")},
        decision="Score the actual grounded LR, facing/cap during departure, collisions, first pipe-top landing and ordinary bound. Earlier prelanding steering is distinct from a continuation begun at a failed late landing; no automatic repair allocation.")
    return {"supplement.json": data, "supplement-plan.json": (json.dumps(plan, indent=2) + "\n").encode()}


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
    print("Prepared/checked4 supplement entries, original-start parent and grounded pre-LR prefix.")


if __name__ == "__main__":
    main()
