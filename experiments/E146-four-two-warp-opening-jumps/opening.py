#!/usr/bin/env python3
"""Search genuine ground and jump order at the original NES warp entrance."""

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
OUT = ROOT / "local/experiments/E146"
MOVIE = ROOT / "experiments/E122-four-two-facing-clip-exit/candidates/world-eight-7711.fm2"
MOVIE_SHA = "2410d4d8c12f2730db20185fd8515c009a3a54cf50688eaa1eb595ee221c5668"
CONTROL = ROOT / "local/experiments/E122/fceux-retimed-roof-001"
SHARED = ROOT / "experiments/E121-four-two-opening-acceleration/opening.py"
spec = importlib.util.spec_from_file_location("opening_e121", SHARED)
physics = importlib.util.module_from_spec(spec)
spec.loader.exec_module(physics)
START, END, GOAL = 7236, 7268, 62 * 16 + 1
FLOOR = 176
AREA = {"0x075f": 3, "0x075c": 1, "0x0770": 1, "0x0772": 3,
        "0x074e": 1, "0x0750": 47, "0x0751": 0, "0x000e": 8}


def signed(byte):
    return byte if byte < 128 else byte - 256


def leap(cache):
    if cache >= 25:
        return FLOOR, -5, 0, 0, 40, 144, 1
    if cache >= 16:
        return FLOOR, -4, 0, 0, 30, 96, 1
    return FLOOR, -4, 0, 0, 32, 112, 1


def fall(v, keep_rising_force):
    y, speed, force, dummy, ascent, descent, state = v
    use_force = ascent if keep_rising_force and speed < 0 else descent
    carry, dummy = divmod(dummy + force, 256)
    y += speed + carry
    carry, force = divmod(force + use_force, 256)
    speed += carry
    if speed >= 4 and force >= 128:
        speed, force = 4, 0
    return y, speed, force, dummy, use_force, descent, state


def feet(x):
    return any(not 64 <= x // 16 + offset < 80 for offset in (3, 12))


def vertical(v, launch, cache, raw_a, old_a, x):
    if launch:
        v = fall(leap(cache), True)
    elif v is not None:
        v = fall(v, raw_a and old_a)
    if v is None:
        return None if feet(x) else (FLOOR, 0, 0, 0, 40, 40, 2)
    if FLOOR <= v[0] <= FLOOR + 4 and v[1] >= 0 and feet(x):
        return None
    return v


def observed_vertical(ram):
    if ram[0x1d] == 0:
        assert ram[0xce] == FLOOR
        return None
    return (ram[0xce], signed(ram[0x9f]), ram[0x433], ram[0x416],
            ram[0x709], ram[0x70a], ram[0x1d])


def control():
    meta = json.loads((CONTROL / "validation.json").read_text())
    path = CONTROL / "trace.csv"
    tc = json.loads((ROOT / "toolchain.json").read_text())
    assert meta["status"] == "complete" and meta["hashes"]["movie"] == physics.digest(MOVIE) == MOVIE_SHA
    assert meta["hashes"]["emulator"] == tc["fceux"]["binary_sha256"]
    assert meta["hashes"]["rom"] == tc["baseline"]["rom_file_sha256"]
    assert physics.digest(path) == meta["trace_sha256"]
    with path.open(newline="") as stream:
        rows = {int(r["frame"]): bytes.fromhex(r["ram_hex"]) for r in csv.DictReader(stream)
                if START <= int(r["frame"]) <= END}
    for frame in range(START + 1, END + 1):
        before, after = rows[frame - 1], rows[frame]
        assert all(a[0x490] == 255 and a[0x785] == 0 and a[0xb5] == 1 for a in (before, after))
        h, v = physics.ram_state(before), observed_vertical(before)
        raw = after[0x6fc]
        raw_a, old_a = bool(raw & 128), bool(before[0x0d] & 128)
        ground = v is None
        launch = ground and raw_a and not old_a
        moved = physics.advance(h, physics.input_class(raw, ground, ground and not launch))
        x = physics.position(before) + moved[0]
        assert (moved, x) == (physics.ram_state(after), physics.position(after)), frame
        assert vertical(v, launch, h[2], raw_a, old_a, x) == observed_vertical(after), frame
    return rows, meta["trace_sha256"]


@lru_cache(maxsize=100_000)
def choices(h, grounded, launch):
    masks = physics.RAW_MASKS if grounded and not launch else range(4)
    outgoing = {}
    for raw in masks:
        after = physics.advance(h, physics.input_class(raw, grounded, grounded and not launch))
        outgoing.setdefault(after, raw)
    return tuple(outgoing.items())


@lru_cache(maxsize=100_000)
def earliest_ground(v):
    updates = 0
    while v is not None:
        v = vertical(v, False, 0, False, False, 24 * 16)
        updates += 1
    return updates


@lru_cache(maxsize=40_000)
def remaining(frame, speed, cache, airtime):
    displacement, raw = 0, max(speed, 0)
    for index in range(1, END - frame + 1):
        cap = 24 if index <= airtime and cache < 25 else 40
        raw = min(raw + 2, cap)
        displacement += raw
    return displacement


def screen():
    rows, trace = control()
    initial = rows[START]
    nodes = {(physics.ram_state(initial), None, False): (physics.position(initial), b"")}
    layers, transitions = [], 0
    for frame in range(START + 1, END + 1):
        following = {}
        for (h, v, old_a), (x, pads) in nodes.items():
            ground = v is None
            raw_as = (False, True) if ground or (v[1] < 0 and v[4] != v[5]) else (False,)
            for raw_a in raw_as:
                launch = ground and raw_a and not old_a
                for moved, raw in choices(h, ground, launch):
                    transitions += 1
                    pos = x + moved[0]
                    if pos < 16 * 16:
                        continue
                    next_v = vertical(v, launch, h[2], raw_a, old_a, pos)
                    airtime = earliest_ground(next_v) if frame < END else 0
                    if pos + remaining(frame, moved[0], moved[2], airtime) < GOAL:
                        continue
                    key = moved, next_v, raw_a
                    stored = following.get(key)
                    if stored is None or pos > stored[0]:
                        following[key] = pos, pads + bytes((raw | (128 if raw_a else 0),))
        assert len(following) <= 1_000_000 and transitions <= 40_000_000, (frame, len(following), transitions)
        nodes = following
        layers.append(dict(frame=frame, states=len(nodes), best_x_ticks=max(x for x, _ in nodes.values())))
    ranked = sorted(((x, h, v, a, pads) for (h, v, a), (x, pads) in nodes.items()), key=lambda r: -r[0])
    assert ranked and ranked[0][0] >= GOAL
    return dict(validation_trace_sha256=trace, validated_updates=END - START, transitions=transitions,
                layers=layers, leading=sum(x > GOAL for x, *_ in ranked),
                leaders=[dict(x_ticks=x, motion=list(h), vertical=v, a=a, pads=list(pads))
                         for x, h, v, a, pads in ranked[:16]])


def replay(report):
    trials = []
    for index, lead in enumerate(report["leaders"], 1):
        frame, edits = START + 1, []
        for raw, group in groupby(lead["pads"]):
            length = sum(1 for _ in group)
            edits.append(dict(frame=frame, length=length, buttons=physics.mask(raw)))
            frame += length
        trials.append(dict(id=f"opening-{index:02d}", edits=edits))
    events = [dict(id="opening", kind="diagnostic", start_frame=END, end_frame=END, when=AREA)]
    job = dict(schema_version=2, branch_frame=START, end_frame=END, trials=trials,
               milestones=events, references={}, continuations=[],
               trace_windows=[dict(start_frame=START, end_frame=END)],
               limits=dict(max_episodes=len(trials) + 1,
                           max_emulated_frames=START + (len(trials) + 2) * (END - START)))
    config = OUT / "opening.json"
    with config.open("x") as stream:
        json.dump(job, stream, indent=2)
        stream.write("\n")
    subprocess.run([sys.executable, "scripts/try_inputs_v2.py", "--movie", str(MOVIE),
                    "--config", str(config), "--out", str(OUT / "opening-001"), "--timeout", "180"],
                   cwd=ROOT, check=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("screen", "replay"))
    args = parser.parse_args()
    OUT.mkdir(parents=True, exist_ok=True)
    model = OUT / "opening-model.json"
    if args.stage == "screen":
        report = screen()
        with model.open("x") as stream:
            json.dump(report, stream, indent=2)
            stream.write("\n")
        print({key: value for key, value in report.items() if key not in ("layers", "leaders")}, flush=True)
        print(report["leaders"][:1], flush=True)
    else:
        replay(json.loads(model.read_text()))


if __name__ == "__main__":
    main()
