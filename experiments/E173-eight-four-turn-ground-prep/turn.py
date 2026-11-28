#!/usr/bin/env python3
"""Compare new floor inputs before the Super Mario Bros. 8-4 turnaround hop."""

import argparse
import importlib.util
from itertools import product
import json
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "local/experiments/E173"
SHARED = ROOT / "experiments/E139-eight-four-two-update-turn/turn.py"
FLOOR_AGES = {4: (24, 27, 25), 5: (26, 28, 26)}
GROUND_MASKS = (0, 1, 2, 3, 64, 65, 66, 67)
PREPARATIONS = tuple(prep for length in (1, 2) for prep in product(GROUND_MASKS, repeat=length))

spec = importlib.util.spec_from_file_location("stock_nes_turn", SHARED)
hop = importlib.util.module_from_spec(spec)
spec.loader.exec_module(hop)


def launch_poses(rows, preparations, floor_ages):
    groups = {}
    for (name, ram), prep in product(rows, preparations):
        stages, movement, witness = hop.prepare(name, ram, prep, floor_ages)
        group = groups.setdefault(stages, {})
        previous = group.get(movement)
        if previous is None or previous[0] < witness[0]:
            group[movement] = witness
    return groups


def new_launches(rows, floor_ages):
    prior = launch_poses(rows, hop.PREPARATIONS, floor_ages)
    for stages, poses in sorted(launch_poses(rows, PREPARATIONS, floor_ages).items()):
        previous = prior.get(stages, {})
        different = {motion: witness for motion, witness in poses.items()
                     if motion not in previous or witness[0] > previous[motion][0]}
        if different:
            yield stages, different


def screen(prefixes, hold, out):
    _, control_hash = hop.control()
    rows = list(hop.anchors(prefixes))
    assert len(rows) == len(prefixes) == 128
    manifest = hop.OUT / "outbound-001/run.json"
    arms = []
    for (jump, floor), poses in new_launches(rows, FLOOR_AGES[hold]):
        try:
            arm = hop.screen_group(jump, floor, poses, hold)
        except AssertionError as error:
            if not (len(error.args) == 1 and isinstance(error.args[0], tuple) and len(error.args[0]) == 3):
                raise
            _, _, frame = error.args[0]
            arm = dict(jump=jump, floor=floor, last_checked_frame=frame, leaders=[], complete=False)
        else:
            arm["complete"] = True
        arm["new_launches"] = len(poses)
        arms.append(arm)
        print({key: value for key, value in arm.items() if key != "leaders"}, flush=True)
    with (out / "turn-model.json").open("x") as stream:
        json.dump(dict(control_trace_sha256=control_hash, outbound_manifest_sha256=hop.digest(manifest),
                       hold=hold, anchor_count=len(rows), arms=arms), stream, indent=2)
        stream.write("\n")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("hold", type=int, nargs="?", choices=FLOOR_AGES)
    parser.add_argument("stage", nargs="?", choices=("screen", "replay"))
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    prefixes = hop.outbound()
    if args.check:
        assert len(PREPARATIONS) == 72 and len(list(hop.anchors(prefixes))) == 128
        hop.control()
        print("Checked the original Super Mario Bros. controller prefixes and pinned comparison trace.")
        return
    if args.hold is None or args.stage is None:
        parser.error("select a hold and a stage")
    out = OUT / f"hold-{args.hold}"
    out.mkdir(parents=True, exist_ok=True)
    if args.stage == "screen":
        screen(prefixes, args.hold, out)
        return
    report = json.loads((out / "turn-model.json").read_text())
    if not any(arm["leaders"] for arm in report["arms"]):
        print("No modeled loaded turn pose qualified for diagnostic replay.")
        return
    hop.run_batch("replay", hop.replay_config(prefixes, report), output=out)


if __name__ == "__main__":
    main()
