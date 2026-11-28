#!/usr/bin/env python3
"""Compare independent steering inputs at the final low NES 8-2 column."""

import argparse
import csv
from dataclasses import replace
from hashlib import file_digest
import importlib.util
from itertools import groupby, product
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory


ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "local/experiments/E170"
PARENT = ROOT / "experiments/E169-eight-two-west-gap-recovery/candidates/descent-low-band.fm2"
PARENT_SHA = "dde33b5d2198daa89b69228f606ecd73774f14b99499ab6d646e2ecece626122"
FOOT_SHA = "4309d466ed8784a2ca0293f1207937f4bf533fc9ac98ec90146a87bcc3a8b477"
MODEL = ROOT / "experiments/E127-one-one-flag-contact-model/screen.py"
SPEC = importlib.util.spec_from_file_location("nes_movement_e127", MODEL)
movement = importlib.util.module_from_spec(SPEC)
sys.modules[SPEC.name] = movement
SPEC.loader.exec_module(movement)
BRANCHES, MODEL_END, END = (12280, 12284), 12302, 12304
MAX_FRONTIER, MAX_TRANSITIONS = 350_000, 8_000_000
LEFT_LIMIT, RIGHT_LIMIT = 3200, 3256
FOOT, LEDGE_MIN, LEDGE_MAX = 3236, 3235, 3245
AIR, GROUND = tuple(range(4)), tuple(lr | b for lr, b in product(range(4), (0, 64)))
AREA = {"0x075f": 7, "0x075c": 1, "0x0770": 1, "0x0772": 3,
        "0x074e": 1, "0x000e": 8, "0x00b5": 1, "0x006d": 12}


def digest(path):
    with path.open("rb") as stream:
        return file_digest(stream, "sha256").hexdigest()


def rows(path):
    with path.open(newline="") as stream:
        yield from csv.DictReader(stream)


def read_trace(path):
    return {int(row["frame"]): bytes.fromhex(row["ram_hex"]) for row in rows(path)}


def read_geometry():
    path = ROOT / "local/experiments/E025/fresh-r000-001/columns.csv"
    assert digest(path) == FOOT_SHA
    col = {int(row["world_column"]): bytes.fromhex(row["tiles_hex"]) for row in rows(path)
           if row["visit"] == "12" and 200 <= int(row["world_column"]) <= 203}
    assert set(col) == set(range(200, 204))
    assert col[202] == bytes(13) and col[203][-2:] == bytes((0x54, 0x54))

    def tile(x, y):
        return col.get(x // 16, bytes(13))[(y - 32) // 16] if 32 <= y < 240 else 0

    movement.tile = tile


def observation():
    folder = OUT / "fceux-parent-001"
    trace = folder / "trace.csv"
    record = json.loads((folder / "validation.json").read_text())
    toolchain = json.loads((ROOT / "toolchain.json").read_text())
    assert record["status"] == "complete" and record["trace_sha256"] == digest(trace)
    assert record["hashes"]["movie"] == PARENT_SHA
    assert record["hashes"]["emulator"] == toolchain["fceux"]["binary_sha256"]
    assert record["hashes"]["rom"] == toolchain["baseline"]["rom_file_sha256"]
    pinned = read_trace(trace)
    archived_folder = ROOT / "local/experiments/E169/fceux-descent-002"
    previous_record = json.loads((archived_folder / "validation.json").read_text())
    archived = archived_folder / "trace.csv"
    assert digest(archived) == previous_record["trace_sha256"] and previous_record["hashes"]["movie"] == PARENT_SHA
    earlier = read_trace(archived)
    common = pinned.keys() & earlier.keys()
    assert len(common) == 16 and all(pinned[frame] == earlier[frame] for frame in common)
    checked = 0
    for frame in range(min(BRANCHES) + 1, MODEL_END + 1):
        before, after = (movement.pose(pinned[f]) for f in (frame - 1, frame))
        if before.y > 196 or after.y > 196:
            break
        assert pinned[frame][0x0E] == 8
        expected, engine = movement.step(before, pinned[frame][0x6FC])
        assert expected == after and engine == 8, (frame, expected, after)
        checked += 1
    assert checked >= 12
    return pinned, checked, digest(trace)


def advance(old, pad):
    if old.movement.state == 0:
        moving = replace(old, movement=movement.motion(old.movement, pad), previous_a=False)
    else:
        moving = movement.airborne(old, pad, launch=False)
    after, engine = movement.contact(moving)
    assert engine == 8
    return after, moving.movement.x16, moving.y


def summarize(branch, frame, after, before_x, before_y, masks, jumps):
    h = after.movement
    return dict(branch=branch, frame=frame, x=h.x16 / 16, y=after.y,
                state=h.state, speed=h.speed, cache=h.cache, force=h.force,
                pre_side_x=before_x / 16, pre_foot_y=before_y,
                masks=list(masks), fresh_a_choices=jumps)


def screen(branch, start):
    frontier = {start: b""}
    retained, advances, peak, completed = {}, 0, 1, True
    for frame in range(branch + 1, MODEL_END + 1):
        following = {}
        if advances + len(frontier) * len(GROUND) > MAX_TRANSITIONS:
            completed = False
            break
        for current, path in frontier.items():
            for pad in GROUND if current.movement.state == 0 else AIR:
                after, x_before, y_before = advance(current, pad)
                advances += 1
                if not LEFT_LIMIT * 16 <= after.movement.x16 < RIGHT_LIMIT * 16 or after.y > 196:
                    continue
                masks = path + bytes((pad,))
                root = after.movement
                contact = root.state == 0 and after.y == 192 and LEDGE_MIN * 16 <= root.x16 < LEDGE_MAX * 16
                if 192 <= y_before <= 196 and LEDGE_MIN * 16 <= x_before < LEDGE_MAX * 16:
                    jumps = []
                    if contact:
                        for lr in AIR:
                            attempt, _ = movement.step(after, lr | 128)
                            if attempt.movement.state == 1 and attempt.y_speed < 0:
                                jumps.append(lr | 128)
                    key = (frame, root.x16, root.speed, root.state, x_before, y_before)
                    retained.setdefault(key, summarize(branch, frame, after, x_before, y_before, masks, jumps))
                if not contact:
                    following.setdefault(after, masks)
        peak = max(peak, len(following))
        if len(following) > MAX_FRONTIER:
            completed = False
            break
        frontier = following
    leaders = sorted(retained.values(), key=lambda p: (bool(p["fresh_a_choices"]), p["state"] == 0,
                                                      p["pre_side_x"], p["speed"], -p["frame"]), reverse=True)
    return dict(branch=branch, advances=advances, largest_frontier=peak, completed=completed,
                contact_poses=sum(p["state"] == 0 for p in leaders),
                fresh_jump_poses=sum(bool(p["fresh_a_choices"]) for p in leaders), leaders=leaders[:6])


def buttons(mask):
    return "".join(letter if mask & (1 << bit) else "." for bit, letter in enumerate("RLDUTSBA"))


def edits(branch, masks):
    frame = branch + 1
    for mask, group in groupby(masks):
        length = sum(1 for _ in group)
        yield dict(frame=frame, length=length, buttons=buttons(mask))
        frame += length


def config(branch, trials):
    def event(label, predicate, previous=None):
        out = dict(id=label, kind="diagnostic", start_frame=branch + 1, end_frame=END,
                   when={**AREA, **predicate})
        if previous:
            out["previous"] = previous
        return out

    ledge = {"0x0086": {"min": LEDGE_MIN % 256, "max": (LEDGE_MAX - 1) % 256},
             "0x00ce": 192, "0x001d": 0}
    events = [event("grounded-low", ledge),
              event("fresh-jump", {"0x001d": 1, "0x009f": {"min": 128, "max": 255}}, ledge)]
    return dict(schema_version=2, branch_frame=branch, end_frame=END, trials=trials, milestones=events,
                references={}, continuations=[], trace_windows=[dict(start_frame=branch, end_frame=END)],
                limits=dict(max_episodes=len(trials) + 1,
                            max_emulated_frames=branch + (len(trials) + 2) * (END - branch)))


def playback(branch, leaders, dry=False):
    distinct = {}
    for lead in leaders:
        for jump in lead["fresh_a_choices"][:1] or [None]:
            masks = bytes(lead["masks"] + ([jump] if jump is not None else []))
            distinct.setdefault(masks, list(edits(branch, masks)))
    if not distinct:
        distinct[b""] = []
    trials = [dict(id=f"lead-{index:02d}", edits=patch) for index, patch in enumerate(distinct.values(), 1)]
    result = config(branch, trials)
    with TemporaryDirectory() as work:
        path = Path(work) / "input.json"
        path.write_text(json.dumps(result, indent=2) + "\n")
        cmd = [sys.executable, "scripts/try_inputs_v2.py", "--movie", str(PARENT), "--config", str(path)]
        out = OUT / f"replay-{branch}-001"
        cmd += ["--check"] if dry else ["--out", str(out), "--timeout", "120"]
        subprocess.run(cmd, cwd=ROOT, check=True)
        if not dry:
            (out / "input-config.json").write_bytes(path.read_bytes())


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--check", action="store_true")
    mode.add_argument("--model", action="store_true")
    mode.add_argument("--replay", action="store_true")
    args = parser.parse_args()
    assert digest(PARENT) == PARENT_SHA
    read_geometry()
    if args.check:
        for branch in BRANCHES:
            playback(branch, [], dry=True)
        return
    path = OUT / "model.json"
    if args.model:
        pinned, checked, trace_sha = observation()
        result = dict(parent_trace_sha256=trace_sha, checked_parent_updates=checked,
                      movement_model_sha256=digest(MODEL), geometry_sha256=FOOT_SHA,
                      branches=[screen(branch, movement.pose(pinned[branch])) for branch in BRANCHES])
        with path.open("x") as stream:
            json.dump(result, stream, indent=2)
            stream.write("\n")
        print(json.dumps([{k: v for k, v in result.items() if k != "leaders"} for result in result["branches"]]))
        return
    for report in json.loads(path.read_text())["branches"]:
        playback(report["branch"], report["leaders"])


if __name__ == "__main__":
    main()
