#!/usr/bin/env python3
"""Screen horizontal recovery after a one-update stock NES turn hop."""

import argparse
import csv
from itertools import groupby
import json
from pathlib import Path
import subprocess
import sys


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
OUT = ROOT / "local/experiments/E134"
CONTROL = ROOT / "local/experiments/E120/fceux-p27h1-001"
MOVIE = HERE / "candidates/one-update-anchor.fm2"
MOVIE_SHA = "41bf30a1b11bb6892e444a303889fd22a217d30a1e67b323eb0171b30a50403f"
sys.path.insert(0, str(ROOT / "experiments/E133-eight-four-airborne-camera-recross"))
from screen import CAMERA, CASTLE, DEADLINE, MOUTH, camera_x, digest, scroll, x_ticks  # noqa: E402

sys.path.insert(0, str(ROOT / "experiments/E121-four-two-opening-acceleration"))
from opening import advance, input_class, mask, ram_state  # noqa: E402

BRANCH, END = 16501, 16532
PREPARATIONS = {16502: (), 16503: (3,), 16504: (2, 3)}
GROUND = tuple((raw, input_class(raw, True, True)) for raw in (0, 1, 2, 3, 64, 65, 66, 67))
AIR = tuple((raw, input_class(raw, False, False)) for raw in range(4))
MARGIN = 8 * 16


def remaining_motion(raw, frame):
    displacement = 0
    for _ in range(frame + 1, DEADLINE + 1):
        if raw > 24:
            raw = min(raw - 2, 24)
        elif 0 <= raw < 11:
            raw = min(raw - 2, -2)
        else:
            raw = max(-40, raw - 2)
        displacement += raw
    return displacement


def control():
    report = json.loads((CONTROL / "validation.json").read_text())
    trace = CONTROL / "trace.csv"
    runtime = json.loads((ROOT / "toolchain.json").read_text())
    assert report["status"] == "complete"
    assert report["hashes"]["movie"] == digest(MOVIE) == MOVIE_SHA
    assert report["hashes"]["emulator"] == runtime["fceux"]["binary_sha256"]
    assert report["hashes"]["rom"] == runtime["baseline"]["rom_file_sha256"]
    assert report["trace_sha256"] == digest(trace)
    with trace.open(newline="") as stream:
        rows = {int(row["frame"]): bytes.fromhex(row["ram_hex"]) for row in csv.DictReader(stream)
                if BRANCH <= int(row["frame"]) <= END}
    for frame in range(BRANCH + 1, END + 1):
        before, after = rows[frame - 1], rows[frame]
        grounded = frame > 16525
        assert before[0x490] == 255 and before[0x785] == before[0x723] == 0
        assert after[0x1D] == (1 if frame < 16525 else 0)
        assert before[0x755] == x_ticks(before) // 16 - camera_x(before)
        option = input_class(after[0x06FC], grounded, grounded)
        motion = advance(ram_state(before), option)
        assert motion == ram_state(after), frame
        assert x_ticks(before) + motion[0] == x_ticks(after), frame
        assert scroll(camera_x(before), x_ticks(before), x_ticks(after)) == camera_x(after), frame
    return rows[BRANCH], report["trace_sha256"]


def run(start, jump):
    ground_on = jump + 23
    x, h, camera = x_ticks(start), ram_state(start), camera_x(start)
    prep = PREPARATIONS[jump]
    for raw in prep:
        h = advance(h, input_class(raw, True, True))
        next_x = x + h[0]
        camera = scroll(camera, x, next_x)
        x = next_x
    assert 16 <= h[2] <= 24
    active = {(x, h): (camera, bytes(prep))}
    transitions = pruned = 0
    counts = []
    for frame in range(jump, END + 1):
        options = AIR if frame <= ground_on else GROUND
        relax = {speed: remaining_motion(speed, frame) for speed in range(-40, 41)}
        next_states = {}
        for (x, h), (camera, history) in active.items():
            assert x // 16 - camera >= 80
            for raw, args in options:
                motion = advance(h, args)
                pos = x + motion[0]
                transitions += 1
                if pos + relax[motion[0]] > MOUTH + MARGIN:
                    pruned += 1
                    continue
                next_camera = min(CAMERA, scroll(camera, x, pos))
                key = pos, motion
                prior = next_states.get(key)
                if prior is None or prior[0] < next_camera:
                    next_states[key] = next_camera, history + bytes((raw | (128 if frame == jump else 0),))
        assert len(next_states) <= 1_000_000 and transitions <= 30_000_000, (frame, len(next_states), transitions)
        active = next_states
        counts.append(dict(frame=frame, states=len(active), loaded=sum(v[0] == CAMERA for v in active.values())))
    loaded = sorted((x + remaining_motion(h[0], END), x, h, history)
                    for (x, h), (camera, history) in active.items() if camera == CAMERA)
    distinct = {}
    for position, x, h, history in loaded:
        distinct.setdefault((x, h[0], h[1], h[3]), dict(bound_ticks=position, x_ticks=x, raw_speed=h[0],
                                                      force=h[1], facing=h[3], pads=list(history)))
        if len(distinct) == 8:
            break
    return dict(jump=jump, ground_on=ground_on, transitions=transitions, pruned=pruned, frames=counts,
                loaded=len(loaded), running_loaded=sum(h[0] <= -25 for _, _, h, _ in loaded),
                qualifying=sum(position <= MOUTH for position, _, _, _ in loaded), leaders=list(distinct.values()))


def edits(pads):
    result = []
    frame = BRANCH + 1
    for raw, group in groupby(pads):
        length = sum(1 for _ in group)
        result.append(dict(frame=frame, length=length, buttons=mask(raw)))
        frame += length
    return result


def config(arms):
    trials = [dict(id=f"j{arm['jump']}-r{index:02d}", edits=edits(row["pads"]))
              for arm in arms for index, row in enumerate(arm["leaders"], 1)]
    events = [
        dict(id="water-loaded", kind="diagnostic", start_frame=BRANCH + 1, end_frame=END,
             when={**CASTLE, "0x0750": 2, "0x0751": 0}),
        dict(id="floor", kind="diagnostic", start_frame=16523, end_frame=END,
             when={**CASTLE, "0x001d": 0, "0x00ce": 128}),
    ]
    return dict(schema_version=2, branch_frame=BRANCH, end_frame=END, trials=trials,
                milestones=events, references={}, continuations=[],
                trace_windows=[dict(start_frame=BRANCH + 1, end_frame=END)],
                limits=dict(max_episodes=len(trials) + 1,
                            max_emulated_frames=BRANCH + (len(trials) + 2) * (END - BRANCH)))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--replay", action="store_true")
    args = parser.parse_args()
    OUT.mkdir(parents=True, exist_ok=True)
    path = OUT / "recovery-model.json"
    if not args.replay:
        first, source_hash = control()
        arms = []
        for jump in PREPARATIONS:
            arm = run(first, jump)
            arms.append(arm)
            print({k: v for k, v in arm.items() if k not in ("frames", "leaders")}, arm["leaders"][:1], flush=True)
        with path.open("x") as stream:
            json.dump(dict(parent_trace_sha256=source_hash, checked_updates=END - BRANCH, arms=arms), stream, indent=2)
            stream.write("\n")
        return
    job = config(json.loads(path.read_text())["arms"])
    cfg = OUT / "recovery.json"
    with cfg.open("x") as stream:
        json.dump(job, stream, indent=2)
        stream.write("\n")
    subprocess.run([sys.executable, "scripts/try_inputs_v2.py", "--movie", str(MOVIE), "--config", str(cfg),
                    "--out", str(OUT / "recovery-001"), "--timeout", "180"], cwd=ROOT, check=True)


if __name__ == "__main__":
    main()
