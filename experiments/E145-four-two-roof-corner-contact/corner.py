#!/usr/bin/env python3
"""Compare actual controller contacts around the stock NES warp roof."""

import argparse
import csv
from functools import lru_cache
import importlib.util
from itertools import groupby
import json
from pathlib import Path
import subprocess
import sys


ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "local/experiments/E145"
ARCHIVE = ROOT / "local/experiments/E132/phase-001"
PARENT = ROOT / "experiments/E123-warp-room-ground-start/candidates/earlier-high-floor.fm2"
PARENT_SHA = "b99164e0af62427c6d02ec3a8b6f1145af6a8f111d83ff48f409f9d7e3229d75"
BRANCH, END = 7469, 7662
CORRECTIONS = ROOT / "local/experiments/E118/fceux-two-west-corrections-001"
SHARED = ROOT / "experiments/E131-four-two-interleaved-roof-turn/screen.py"
spec = importlib.util.spec_from_file_location("roof_screen_e131", SHARED)
roof = importlib.util.module_from_spec(spec)
spec.loader.exec_module(roof)


@lru_cache(maxsize=150_000)
def lateral(h, raw, bits):
    if not raw or raw & bits == raw:
        return roof.advance(h, roof.AIR_CHOICES[raw])
    speed, force, cached, facing, moving, running, timer = h
    cap = 40 if cached >= 25 else 24
    friction = 228 if cached >= 25 else 208 if running else 152
    if facing != moving:
        friction *= 2
    effective = raw & bits
    if effective or speed:
        right = bool(effective & 1) if effective else speed < 0
        delta, force = divmod(force + (friction if right else -friction), 256)
        speed = min(cap, speed + delta) if right else max(-cap, speed + delta)
    moving = (1 if speed > 0 else 2) if speed else moving
    return speed, force, abs(speed), facing, moving, running, max(timer - 1, 0)


def impede(x, h, direction):
    speed = h[0]
    if direction == 1 and speed >= 0:
        x -= 16
        h = (0, *h[1:])
    if direction == 2 and speed <= 0:
        x += 16
        h = (0, *h[1:])
    return x, h, 255 ^ direction


def step(current, raw, tiles, gravity):
    x, h, state, y, speed, force, remainder, old_bits = current
    h = lateral(h, raw, old_bits)
    x += h[0]
    whole, remainder = divmod(remainder + force, 256)
    y += speed + whole
    increment, force = divmod(force + gravity, 256)
    speed += increment
    if speed >= 4 and force >= 128:
        speed, force = 4, 0
    if not 864 <= x // 16 < 1010 or not 32 <= y <= 132:
        return None
    ix = x // 16
    foot = any(tiles[((ix + offset) // 16, (y + 32) // 16)] for offset in (3, 12))
    if foot and y % 16 >= 5:
        x, h, bits = impede(x, h, h[4])
        return x, h, state, y, speed, force, remainder, bits
    if foot:
        state, y, speed, force = 0, y & 240, 0, 0
    bits = 255
    for offset, side in ((2, 2), (13, 1)):
        if tiles[((ix + offset) // 16, (y + 24) // 16)]:
            x, h, bits = impede(x, h, side)
            break
    return x, h, state, y, speed, force, remainder, bits


def pose(ram):
    return (*roof.pose(ram), ram[0x490])


def validate(tiles, clean):
    for frame in range(7632, 7660):
        before, after = clean[frame - 1], clean[frame]
        assert step(pose(before), after[0x6fc] & 3, tiles, 144) == pose(after), frame
    trace = CORRECTIONS / "trace.csv"
    report = json.loads((CORRECTIONS / "validation.json").read_text())
    assert report["status"] == "complete"
    assert roof.digest(trace) == report["trace_sha256"] == "8ffd090b430e522aa0e7732bb361eac5e5c0e74d555ac3166da887b1eca11c87"
    with trace.open(newline="") as stream:
        rows = {int(row["frame"]): bytes.fromhex(row["ram_hex"]) for row in csv.DictReader(stream)
                if 7652 <= int(row["frame"]) <= 7658}
    for frame in range(7653, 7659):
        before, after = rows[frame - 1], rows[frame]
        assert step(pose(before), after[0x6fc] & 3, tiles, 96) == pose(after), frame
    return dict(clean_updates=28, correction_updates=6, correction_trace_sha256=report["trace_sha256"])


def observed():
    run = json.loads((ARCHIVE / "run.json").read_text())
    path = ARCHIVE / "milestones.csv"
    assert run["status"] == "complete" and roof.digest(PARENT) == PARENT_SHA
    assert roof.digest(path) == run["outputs_sha256"][path.name] == "cfbc80d3baaf3a1d950fb0c88ed81a7073b846015323d15359efab02f2049b33"
    with path.open(newline="") as stream:
        for row in csv.DictReader(stream):
            if row["milestone_id"] == "first-drop" and row["episode_id"] != "baseline":
                ram = bytes.fromhex(row["ram_hex"])
                assert ram[0x490] == 255 and ram[0x70a] == 144
                yield row["episode_id"], int(row["frame"]), pose(ram)


def search():
    clean, tiles, control_hash = roof.control()
    checks = validate(tiles, clean)
    starts = list(observed())
    assert len(starts) == 912
    by_frame = {}
    frames = {}
    for label, frame, state in starts:
        by_frame.setdefault(frame, []).append((label, state))
        frames[label] = frame
    active, supports, transitions, peak = {}, {}, 0, 0
    for frame in range(min(by_frame), END):
        for label, state in by_frame.get(frame, ()):
            active.setdefault((state, False), (label, b""))
        following = {}
        for (state, touched), (label, pads) in active.items():
            raw_options = range(4) if state[3] < 56 else (2,)
            for raw in raw_options:
                transitions += 1
                after = step(state, raw, tiles, 144)
                if after is None:
                    continue
                here_touched = touched or after[-1] != 255
                witness = (label, pads + bytes((raw,)))
                if after[2] == 0:
                    if after[3] == 128 and after[0] >= 916 * 16:
                        supports.setdefault((frame + 1, after, here_touched), witness)
                else:
                    following.setdefault((after, here_touched), witness)
        active = following
        peak = max(peak, len(active))
        assert peak <= 1_000_000 and transitions <= 30_000_000, (frame, peak, transitions)
    ranked = sorted((roof.optimistic_x(frame, p[0], p[1][0]), frame, p[0], p[1], touched, label, pads)
                    for (frame, p, touched), (label, pads) in supports.items())
    leaders = []
    for touched, limit in ((True, 16), (False, 8)):
        distinct = {}
        for bound, frame, x, h, contact, label, pads in ranked:
            if contact != touched:
                continue
            distinct.setdefault((frame, x, h[0], h[1]),
                                dict(frame=frame, x_ticks=x, motion=list(h), bound_ticks=bound,
                                     contact=contact, label=label, start=frames[label], pads=list(pads)))
            if len(distinct) == limit:
                break
        leaders.extend(distinct.values())
    return dict(control_trace_sha256=control_hash, validation=checks, starts=len(starts),
                transitions=transitions, peak=peak, supports=len(supports),
                contact_supports=sum(touched for _, _, touched in supports),
                qualifying=sum(bound <= roof.MOUTH for bound, *_ in ranked), leaders=leaders)


def pads_from_movie(movie):
    return [row.split("|")[2] for row in movie.read_text().splitlines() if row.startswith("|")]


def replay(report):
    manifest = json.loads((ARCHIVE / "run.json").read_text())
    trials = []
    for index, lead in enumerate(report["leaders"], 1):
        path = ARCHIVE / "candidates" / f"{lead['label']}.fm2"
        assert roof.digest(path) == manifest["candidate_sha256"][path.name]
        pads = pads_from_movie(path)[BRANCH:lead["start"]]
        pads.extend(roof.mask(raw) for raw in lead["pads"])
        pads.extend([".L......"] * (END - lead["frame"]))
        assert len(pads) == END - BRANCH
        frame, edits = BRANCH + 1, []
        for pad, group in groupby(pads):
            length = sum(1 for _ in group)
            edits.append(dict(frame=frame, length=length, buttons=pad))
            frame += length
        trials.append(dict(id=f"fall-{index:02d}", edits=edits))
    milestone = dict(id="support", kind="diagnostic", start_frame=7654, end_frame=END,
                     when={**roof.AREA, "0x001d": 0, "0x00ce": 128, "0x006d": 3,
                           "0x0086": {"min": 148, "max": 199}})
    job = dict(schema_version=2, branch_frame=BRANCH, end_frame=END, trials=trials,
               milestones=[milestone], references={}, continuations=[],
               trace_windows=[dict(start_frame=7629, end_frame=END)],
               limits=dict(max_episodes=len(trials) + 1,
                           max_emulated_frames=BRANCH + (len(trials) + 2) * (END - BRANCH)))
    path = OUT / "corner.json"
    with path.open("x") as stream:
        json.dump(job, stream, indent=2)
        stream.write("\n")
    subprocess.run([sys.executable, "scripts/try_inputs_v2.py", "--movie", str(PARENT),
                    "--config", str(path), "--out", str(OUT / "corner-001"), "--timeout", "180"],
                   cwd=ROOT, check=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("screen", "replay"))
    args = parser.parse_args()
    OUT.mkdir(parents=True, exist_ok=True)
    path = OUT / "corner-model.json"
    if args.stage == "screen":
        report = search()
        with path.open("x") as stream:
            json.dump(report, stream, indent=2)
            stream.write("\n")
        print({key: value for key, value in report.items() if key != "leaders"}, flush=True)
        print(report["leaders"][:2], flush=True)
    else:
        replay(json.loads(path.read_text()))


if __name__ == "__main__":
    main()
