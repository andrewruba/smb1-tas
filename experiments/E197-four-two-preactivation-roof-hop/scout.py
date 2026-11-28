#!/usr/bin/env python3
"""Compare pre-lock jumps on the original NES 4-2 warp-room roof."""

import argparse
import csv
from itertools import groupby, product
import json
from pathlib import Path
import subprocess
import sys


ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "local/experiments/E197"
sys.path.insert(0, str(ROOT / "experiments/E131-four-two-interleaved-roof-turn"))
import screen as roof  # noqa: E402

BRANCH, END = 7584, 7660
RIGHT, LEFT, A = 65, 66, 128
RANGES = (range(7586, 7597), range(7, 26), (RIGHT, LEFT), range(7612, 7630))


def source():
    _, terrain, trace_sha = roof.control()
    trace = roof.CONTROL / "trace.csv"
    with trace.open(newline="") as stream:
        states = {int(row["frame"]): bytes.fromhex(row["ram_hex"]) for row in csv.DictReader(stream)
                  if BRANCH <= int(row["frame"]) <= roof.BRANCH}
    for frame in range(BRANCH + 1, roof.BRANCH + 1):
        parent, current = states[frame - 1], states[frame]
        assert parent[0x1D] == current[0x1D] == 0 and parent[0xCE] == current[0xCE] == 32
        expected = roof.advance(roof.ram_state(parent), roof.input_class(current[0x6FC], True, True))
        assert expected == roof.ram_state(current) and roof.position(parent) + expected[0] == roof.position(current)
    return states, terrain, trace_sha


def pads(launch, hold, prepare, brake):
    schedule = bytearray([RIGHT] * (END - BRANCH))
    schedule[launch - BRANCH - 2] = prepare
    schedule[brake - BRANCH - 1:] = bytes([LEFT] * (END - brake + 1))
    for frame in range(launch, launch + hold):
        schedule[frame - BRANCH - 1] |= A
    return schedule


def tile(terrain, x, y):
    if x < 864:
        return 768 <= x and 64 <= y <= 79
    return terrain.get((x // 16, y // 16), 0)


def fall(hop, gravity):
    y, speed, force, fraction = hop
    carry, fraction = divmod(fraction + force, 256)
    y += speed + carry
    carry, force = divmod(force + gravity, 256)
    speed += carry
    if speed >= 4 and force >= 128:
        speed, force = 4, 0
    return y, speed, force, fraction


def observe(pad_rows, launch, hold, start, terrain):
    x, horizontal = roof.position(start), roof.ram_state(start)
    preparation = pad_rows[launch - BRANCH - 2]
    horizontal = roof.advance(horizontal, roof.input_class(preparation, True, True))
    x += horizontal[0]
    assert horizontal[2] >= 25
    hop = (32, -5, 0, 0)
    clearance = None
    for frame in range(launch, END + 1):
        raw = pad_rows[frame - BRANCH - 1]
        horizontal = roof.advance(horizontal, roof.input_class(raw, False, False))
        x += horizontal[0]
        forced_rise = frame == launch or (frame < launch + hold and hop[1] < 0)
        hop = fall(hop, 40 if forced_rise else 144)
        y, vy, _, _ = hop
        if x < 768 * 16 or x >= 1010 * 16 or y > 132:
            break
        if y < 32:
            continue
        ix = x // 16
        foot = vy >= 0 and any(tile(terrain, ix + offset, y + 32) for offset in (3, 12))
        if foot:
            if 128 <= y <= 132 and not any(tile(terrain, ix + offset, 152) for offset in (2, 13)):
                return clearance, (frame, x, horizontal[0], horizontal[1])
            break
        if any(tile(terrain, ix + offset, y + 24) for offset in (2, 13)):
            break
        if clearance is None and 56 <= y <= 63 and horizontal[0] < 0:
            clearance = (frame, x, horizontal[0], horizontal[1])
    return clearance, None


def screen():
    states, terrain, trace_sha = source()
    ranked = ({}, {})
    for launch, hold, prepare, brake in product(*RANGES):
        buttons = pads(launch, hold, prepare, brake)
        observed = observe(buttons, launch, hold, states[launch - 2], terrain)
        for group, spot in zip(ranked, observed):
            if spot is not None:
                group.setdefault(spot, dict(launch=launch, hold=hold, prepare=prepare, brake=brake))

    groups = []
    for label, group in zip(("clearance", "support"), ranked):
        ordering = sorted(group, key=lambda pose: roof.optimistic_x(*pose[:3]))
        leaders = [dict(pose=pose, bound_ticks=roof.optimistic_x(*pose[:3]), **group[pose]) for pose in ordering[:8]]
        groups.append(dict(label=label, distinct=len(group), leaders=leaders))
    return dict(trace_sha256=trace_sha, histories=7524, groups=groups)


def configuration(groups):
    trials, seen = [], set()
    for group in groups:
        for leader in group["leaders"]:
            form = tuple(leader[key] for key in ("launch", "hold", "prepare", "brake"))
            if form in seen:
                continue
            seen.add(form)
            frame, edits = BRANCH + 1, []
            for raw, repeat in groupby(pads(*form)):
                length = sum(1 for _ in repeat)
                edits.append(dict(frame=frame, length=length, buttons=roof.mask(raw)))
                frame += length
            trials.append(dict(id=f"j{form[0]}-a{form[1]}-p{form[2]}-l{form[3]}", edits=edits))
    events = (
        ("activation", 7596, 7629, {"0x06d6": 6}),
        ("west-clearance", 7626, END, {"0x00ce": {"min": 56, "max": 63}, "0x0057": {"min": 128, "max": 255}}),
        ("pipe-support", 7630, END, {"0x00ce": 128, "0x001d": 0}),
    )
    milestones = [dict(id=label, kind="diagnostic", start_frame=first, end_frame=last,
                       when={**roof.AREA, **pose}) for label, first, last, pose in events]
    return dict(schema_version=2, branch_frame=BRANCH, end_frame=END, trials=trials, milestones=milestones,
                references={}, continuations=[], trace_windows=[dict(start_frame=BRANCH, end_frame=END)],
                limits=dict(max_episodes=len(trials) + 1,
                            max_emulated_frames=BRANCH + (len(trials) + 2) * (END - BRANCH)))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("check", "screen", "replay"))
    args = parser.parse_args()
    if args.stage == "check":
        source()
        sample = dict(launch=7586, hold=7, prepare=RIGHT, brake=7612)
        manifest = configuration([dict(leaders=[sample])])
        sys.path.insert(0, str(ROOT / "scripts"))
        from try_inputs_v2 import h, validate_config
        _, _, _, inputs = h.read_movie(roof.MOVIE)
        print(validate_config(manifest, inputs)["bounds"])
        return
    OUT.mkdir(parents=True, exist_ok=True)
    report = OUT / "model.json"
    if args.stage == "screen":
        data = screen()
        with report.open("x") as stream:
            json.dump(data, stream, indent=2)
            stream.write("\n")
        print([(group["label"], group["distinct"], group["leaders"][:1]) for group in data["groups"]])
        return
    config = configuration(json.loads(report.read_text())["groups"])
    if not config["trials"]:
        print("No modeled clearance or support to replay.")
        return
    path = OUT / "scout.json"
    with path.open("x") as stream:
        json.dump(config, stream, indent=2)
        stream.write("\n")
    subprocess.run([sys.executable, "scripts/try_inputs_v2.py", "--movie", str(roof.MOVIE), "--config", str(path),
                    "--out", str(OUT / "scout-001"), "--timeout", "180"], cwd=ROOT, check=True)


if __name__ == "__main__":
    main()
