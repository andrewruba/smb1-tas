#!/usr/bin/env python3
"""Screen the two-update hop on the original NES fish-room turn."""

import argparse
import csv
from itertools import product
import json
from pathlib import Path
import subprocess
import sys


ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "local/experiments/E139"
sys.path.insert(0, str(ROOT / "experiments/E120-eight-four-short-hop-brake"))
from scout import BRAKES, BRANCH, IDLE, LEFT, PARENT, PARENT_HASH, phase_edits, spans  # noqa: E402
sys.path.insert(0, str(ROOT / "experiments/E134-eight-four-shorter-turn-recovery"))
from recover import (AIR, CAMERA, CASTLE, END, GROUND, MARGIN, MOUTH, advance, camera_x,  # noqa: E402
                     control, digest, input_class, mask, ram_state, remaining_motion, scroll, x_ticks)

START = 16501
PREPARATIONS = ((), (2,), (3,), (2, 2), (3, 2), (2, 3))
ROOM = {**CASTLE, "0x006d": 13, "0x00b5": 1}
FLOOR = {**ROOM, "0x001d": 0, "0x00ce": 128, "0x0490": 255}


def outbound():
    assert digest(PARENT) == PARENT_HASH
    stock = [row.split("|")[2] for row in PARENT.read_text().splitlines() if row.startswith("|")]
    prefixes = {}
    for brake, phase in product(BRAKES, range(32)):
        pads = phase_edits(stock, phase)
        pads.update(dict.fromkeys(range(16490, brake), IDLE))
        pads.update(dict.fromkeys(range(brake, START + 1), LEFT))
        prefixes[f"b{brake}-p{phase:02d}"] = pads
    return prefixes


def scout_config(prefixes):
    trials = [dict(id=name, edits=spans(pads)) for name, pads in prefixes.items()]
    events = [dict(id="start", kind="diagnostic", start_frame=START, end_frame=START, when=FLOOR)]
    return config(trials, events, START, START)


def config(trials, events, first_trace, end):
    return dict(schema_version=2, branch_frame=BRANCH, end_frame=end, trials=trials,
                milestones=events, references={}, continuations=[],
                trace_windows=[dict(start_frame=first_trace, end_frame=end)],
                limits=dict(max_episodes=len(trials) + 1,
                            max_emulated_frames=BRANCH + (len(trials) + 2) * (end - BRANCH)))


def run_batch(name, job, output=OUT):
    path = output / f"{name}.json"
    with path.open("x") as stream:
        json.dump(job, stream, indent=2)
        stream.write("\n")
    subprocess.run([sys.executable, "scripts/try_inputs_v2.py", "--movie", str(PARENT),
                    "--config", str(path), "--out", str(output / f"{name}-001"), "--timeout", "240"],
                   cwd=ROOT, check=True)


def anchors(prefixes):
    run = OUT / "outbound-001"
    manifest = json.loads((run / "run.json").read_text())
    milestones = run / "milestones.csv"
    assert manifest["status"] == "complete" and digest(milestones) == manifest["outputs_sha256"][milestones.name]
    assert manifest["counters"]["episodes"] == len(prefixes) + 1
    with milestones.open(newline="") as stream:
        for row in csv.DictReader(stream):
            if row["episode_id"] in prefixes:
                assert row["frame"] == str(START)
                yield row["episode_id"], bytes.fromhex(row["ram_hex"])


def prepare(name, ram, prep, floor_offsets=(22, 24, 22)):
    x, movement, camera = x_ticks(ram), ram_state(ram), camera_x(ram)
    assert ram[0x785] == ram[0x723] == 0 and ram[0x00D] < 128
    for raw in prep:
        movement = advance(movement, input_class(raw, True, True))
        after = x + movement[0]
        camera = scroll(camera, x, after)
        x = after
    jump = START + len(prep) + 1
    speed_band = int(movement[2] >= 16) + int(movement[2] >= 25)
    floor = jump + floor_offsets[speed_band]
    return (jump, floor), (x, movement), (min(CAMERA, camera), name, bytes(prep))


def screen_group(jump, floor, active, hold=2):
    transitions, counts = 0, []
    for frame in range(jump, END + 1):
        options = AIR if frame <= floor else GROUND
        relax = {speed: remaining_motion(speed, frame) for speed in range(-40, 41)}
        next_states = {}
        for (x, movement), (camera, root, pads) in active.items():
            assert x // 16 - camera >= 80
            for raw, arguments in options:
                after = advance(movement, arguments)
                pos = x + after[0]
                transitions += 1
                if pos + relax[after[0]] > MOUTH + MARGIN:
                    continue
                new_camera = min(CAMERA, scroll(camera, x, pos))
                key = pos, after
                stored = next_states.get(key)
                if stored is None or stored[0] < new_camera:
                    button = raw | (128 if frame < jump + hold else 0)
                    next_states[key] = new_camera, root, pads + bytes((button,))
        assert len(next_states) <= 1_000_000 and transitions <= 30_000_000, (jump, floor, frame)
        counts.append(len(next_states))
        active = next_states
    loaded = sorted((x + remaining_motion(m[0], END), x, m, root, pads)
                    for (x, m), (camera, root, pads) in active.items() if camera == CAMERA)
    leaders = {}
    for bound, x, m, root, pads in loaded:
        leaders.setdefault((x, m[0], m[1], m[3]),
                           dict(bound_ticks=bound, x_ticks=x, raw_speed=m[0], force=m[1],
                                facing=m[3], root=root, pads=list(pads)))
        if len(leaders) == 8:
            break
    return dict(jump=jump, floor=floor, transitions=transitions, peak=max(counts),
                loaded=len(loaded), running=sum(m[0] <= -25 for _, _, m, _, _ in loaded),
                qualifying=sum(bound <= MOUTH for bound, *_ in loaded), leaders=list(leaders.values()))


def screen(prefixes, output=OUT, hold=2, floor_offsets=(22, 24, 22)):
    _, control_hash = control()
    rows = list(anchors(prefixes))
    groups = {}
    for (name, ram), prep in product(rows, PREPARATIONS):
        stages, key, state = prepare(name, ram, prep, floor_offsets)
        group = groups.setdefault(stages, {})
        if key not in group or group[key][0] < state[0]:
            group[key] = state
    arms = []
    for (jump, floor), group in sorted(groups.items()):
        arm = screen_group(jump, floor, group, hold)
        arms.append(arm)
        print({key: val for key, val in arm.items() if key != "leaders"}, flush=True)
    with (output / "turn-model.json").open("x") as stream:
        json.dump(dict(control_trace_sha256=control_hash, anchor_count=len(rows), arms=arms), stream, indent=2)
        stream.write("\n")


def replay_config(prefixes, report):
    trials = []
    for arm in report["arms"]:
        for index, leader in enumerate(arm["leaders"], 1):
            pads = prefixes[leader["root"]].copy()
            pads.update((frame, mask(raw)) for frame, raw in enumerate(leader["pads"], START + 1))
            label = f"j{arm['jump']}-f{arm['floor']}-{index:02d}"
            trials.append(dict(id=label, edits=spans(pads)))
    events = [
        dict(id="loaded", kind="diagnostic", start_frame=START + 1, end_frame=END,
             when={**ROOM, "0x0750": 2, "0x0751": 0}),
        dict(id="floor", kind="diagnostic", start_frame=16524, end_frame=END, when=FLOOR),
    ]
    return config(trials, events, START, END)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("outbound", "screen", "replay"))
    args = parser.parse_args()
    OUT.mkdir(parents=True, exist_ok=True)
    prefixes = outbound()
    if args.stage == "outbound":
        run_batch("outbound", scout_config(prefixes))
    elif args.stage == "screen":
        screen(prefixes)
    else:
        report = json.loads((OUT / "turn-model.json").read_text())
        run_batch("replay", replay_config(prefixes, report))


if __name__ == "__main__":
    main()
