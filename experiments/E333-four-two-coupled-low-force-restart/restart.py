#!/usr/bin/env python3
"""Compare coupled stock NES inputs at the first 4-2 shelf restart."""

import argparse
from collections import namedtuple
from functools import cache
from itertools import product
import json
from pathlib import Path
import shutil
import subprocess
import sys


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path[:0] = [str(ROOT / "experiments" / name) for name in (
    "E200-four-two-clip-jump-edge", "E129-eight-four-raised-side-clearance", "E320-four-two-fast-release-source",
)]
from entrance_bound import horizontal, masked_step
import bound
import carry


START, CUT, LAST, CHECK = 6796, 6800, 6820, 6843
TARGET, SEPARATION = 9026, 132
MAX_LAYER, MAX_ADVANCES = 400_000, 12_000_000
ARCHIVE = ROOT / "local/experiments"
OUT = ARCHIVE / "E333"
VERIFY = ROOT / "experiments/E105-eight-four-nearer-fish/verify.py"
ROOTS = {
    "remake": ("E311-four-two-native-remake-start/candidates/remake-from-r000.fm2", "E311/fceux-transfer-001"),
    "early": ("E318-four-two-early-charged-wall-jump/candidates/early-wall-jump.fm2", "E318/pinned-early-wall-jump"),
    "speed": ("E294-four-two-low-force-wall-recovery/candidates/recovery.fm2", "E294/direct-recovery"),
}
Pose = namedtuple("Pose", "x y motion state vy force fraction gravity fall previous_a sides camera timer")
AIR = (0, 1, 2, 3, 64, 65, 66, 67)
RIGHT, COAST = 65, 64


def observed(ram):
    return Pose(carry.x16(ram), ram[0xCE], bound.movement(ram), ram[0x1D], carry.signed(ram[0x9f]),
                ram[0x433], ram[0x416], ram[0x709], ram[0x70A], bool(ram[0x0D] & 128),
                ram[0x490] & 3, carry.camera(ram), ram[0x785])


def terrain(ram):
    return {(x, y): ram[(0x500 if x // 16 % 32 < 16 else 0x5D0) + x // 16 % 16 + y - 32]
            for x, y in product(range(448, 577, 16), range(64, 209, 16))}


def solid(tiles, x, y):
    metatile = tiles[x & ~15, y & ~15]
    assert metatile in (0, 0x52, 0x54, 0x5A), (x, y, metatile)
    return metatile != 0


@cache
def steer(motion, raw, ground, launch, sides):
    return masked_step(motion, horizontal.input_class(raw, ground, ground and not launch), sides)


def move(tiles, old, pad):
    x, y, motion, state, speed, force, fraction, gravity, fall, previous, sides, camera, timer = old
    ground = state == 0
    a = bool(pad & 128)
    launch = ground and a and not previous
    if launch:
        speed, gravity, fall = ((-5, 40, 144) if motion[2] >= 25 else
                                (-4, 30, 96) if motion[2] >= 16 else (-4, 32, 112))
        state, force, fraction = 1, 0, 0
    motion = steer(motion, pad & 127, ground, launch, sides)
    prior_x, x = x // 16, x + motion[0]
    px = x // 16
    timer = max(0, timer - 1)
    relative, scroll = prior_x - camera, px - prior_x
    if not timer and relative >= 80 and scroll > 0:
        camera += scroll if relative >= 112 else max(1, scroll - 1)
    if ground and not launch:
        state = 2
    else:
        if state == 2 or speed >= 0 or not (launch or previous and a):
            gravity = fall
        whole, fraction = divmod(fraction + force, 256)
        y += speed + whole
        whole, force = divmod(force + gravity, 256)
        speed += whole
        if speed >= 4 and force >= 128:
            speed, force = 4, 0

    if speed < 0 and y % 16 >= 4 and solid(tiles, px + 8, y + 18):
        speed = 1
    foot = speed >= 0 and (solid(tiles, px + 3, y + 32) or solid(tiles, px + 12, y + 32))
    if foot and y % 16 >= 5:
        direction = motion[4]
    else:
        if foot:
            y &= ~15
            state = speed = force = 0
        direction = (2 if solid(tiles, px + 2, y + 24) else
                     1 if solid(tiles, px + 13, y + 24) else 0)
    if (direction == 1 and motion[0] >= 0) or (direction == 2 and motion[0] <= 0):
        x += 16 if direction == 2 else -16
        motion = (0, *motion[1:])
        timer = 16
    return Pose(x, y, motion, state, speed, force, fraction, gravity, fall, a, 3 & ~direction, camera, timer)


def support(pose):
    return pose.y == 112 and pose.state == 0 and pose.sides == 3


def seed(label):
    movie, trace = ROOTS[label]
    source = ROOT / "experiments" / movie
    return source, carry.pin_samples(source, ARCHIVE / trace)


def controls():
    roots, proof = {}, {}
    for label in ROOTS:
        movie, (rows, trace) = seed(label)
        root = observed(rows[START])
        tiles = terrain(rows[START])
        assert (root.state, root.y, root.camera) == (0, 128, 361)
        stop = next(f for f in range(START + 1, LAST + 1) if support(observed(rows[f])))
        for frame in range(START, stop + 1):
            raw = rows[frame]
            look = observed(raw)
            assert raw[0x0E] == 8 and raw[0xB5] == raw[0x754] == 1
            assert all(raw[i] == 0 for i in (0x704, 0x716, 0x723, 0x3A1, 0x70e))
            assert raw[0x755] == look.x // 16 - look.camera
            assert terrain(raw) == tiles
            if frame > START:
                expected = move(tiles, observed(rows[frame - 1]), raw[0x6FC])
                assert expected == look, (label, frame, expected, look)
        roots[label] = root, tiles
        proof[label] = dict(movie_sha256=carry.digest(movie), trace_sha256=trace,
                            checked_updates=stop - START, first_support=stop)
    assert roots["remake"][1] == roots["early"][1] == roots["speed"][1]
    return roots, proof


def actions(frame, pose, held, coasts):
    if frame <= CUT:
        pads = horizontal.RAW_MASKS if pose.state == 0 else AIR
    elif held == -1:
        return
    else:
        pads = (RIGHT, COAST) if coasts < 2 else (RIGHT,)
    consecutive = held in (1, 2, 3) or (held == -1 and frame <= CUT and pose.state == 0)
    keep = max(held, 0) + 1
    for pad in pads:
        following_coasts = coasts + int(frame > CUT and pad == COAST)
        yield pad, min(held, 0), following_coasts
        if consecutive:
            yield pad | 128, keep, following_coasts


def projection(pose, frame):
    pace = pose.x + bound.relaxed_motion(pose.motion[0], CHECK - frame)
    held = pose.x + bound.relaxed_motion(pose.motion[0], max(0, pose.timer - 1))
    return pace, held // 16 - pose.camera


def describe(label, frame, pose, pads):
    pace, separation = projection(pose, frame)
    return dict(root=label, frame=frame, x=pose.x / 16, camera=pose.camera, motion=pose.motion,
                timer=pose.timer, fraction=pose.fraction, gravity=pose.gravity, fall=pose.fall,
                pace_ticks=pace, possible_offset=separation, pads=list(pads))


def screen(roots):
    updates = 0
    outcomes = {}
    supports = {}
    for label, (root, tiles) in roots.items():
        active = {(root, -1, 0): b""}
        layers, peak = [], 0
        for frame in range(START + 1, LAST + 1):
            following, landed = {}, 0
            for (old, held, coasts), path in active.items():
                for pad, next_held, next_coasts in actions(frame, old, held, coasts):
                    updates += 1
                    pose = move(tiles, old, pad)
                    if support(pose):
                        supports.setdefault((label, frame, pose), path + bytes((pad,)))
                        landed += 1
                    else:
                        following.setdefault((pose, next_held, next_coasts), path + bytes((pad,)))
            assert len(following) <= MAX_LAYER and updates <= MAX_ADVANCES, (label, frame, len(following), updates)
            layers.append(dict(frame=frame, live=len(following), support_arrivals=landed))
            peak = max(peak, len(following))
            active = following
        outcomes[label] = dict(layers=layers, peak=peak, unique_supports=sum(k[0] == label for k in supports))
    choices = sorted((describe(*key, path) for key, path in supports.items()),
                     key=lambda r: (-r["pace_ticks"], -r["possible_offset"], r["frame"], r["root"], r["pads"]))
    joint = [r for r in choices if r["possible_offset"] >= SEPARATION]
    eligible = {}
    for row in joint:
        if row["pace_ticks"] < TARGET:
            break
        key = (row["frame"], row["x"], row["camera"], row["motion"], row["timer"])
        eligible.setdefault(key, row)
    bounds = []
    for (frame, x, camera, motion, timer), row in list(eligible.items())[:32]:
        result, count = bound.search(frame, int(x * 16), motion, 200_000)
        bounds.append({**row, "exact_bound_ticks": result, "bound_advances": count})
    bounds.sort(key=lambda r: (-r["exact_bound_ticks"], -r["possible_offset"], r["frame"]))

    def first_per_root(records):
        return {label: next((r for r in records if r["root"] == label), None) for label in roots}

    return dict(moves=updates, roots=outcomes, best_camera_pace=first_per_root(joint),
                best_pace=first_per_root(choices), eligible=len(eligible), tested_bounds=bounds)


def selected(report):
    bounds = report["tested_bounds"]
    rows = [*bounds[:2], *report["best_camera_pace"].values(), *report["best_pace"].values()]
    values = {(row["root"], tuple(row["pads"])): row for row in rows if row is not None}
    return list(values.values())


def pad_text(pad):
    return "".join(char if pad & (1 << index) else "." for index, char in enumerate("RLDUTSBA"))


def suffix(index, row, original):
    frame = row["frame"]
    prefix = tuple(pad_text(raw) for raw in row["pads"])
    assert len(prefix) == frame - START
    policies = {
        "right": (carry.RIGHT,) * (CHECK - frame),
        "relative": (carry.RIGHT, carry.BRAKE, "R.....BA") + (carry.RIGHT,) * (CHECK - frame - 3),
        "dates": tuple(original[f] for f in range(frame + 1, CHECK + 1)),
    }
    for name, tail in policies.items():
        yield f"support-{index}-{name}", prefix + tail


def native(roots, model, play):
    carry.OUT = OUT
    stock, _ = seed("remake")
    _, lines, indices, _ = carry.fm2.read_movie(stock)
    original = {f: lines[indices[f - 1]].split(b"|")[2].decode("ascii").replace(" ", ".")
                for f in range(START + 1, CHECK + 1)}
    candidates, receipts = [], {}
    chosen = selected(model)
    assert len(chosen) <= 8
    for label in ROOTS:
        movie, (pinned, _) = seed(label)
        schedules = {name: (pads, row) for index, row in enumerate(chosen) if row["root"] == label
                     for name, pads in suffix(index, row, original)}
        job = carry.job_for(movie, START, CHECK, ((name, pads) for name, (pads, _) in schedules.items()), [(START, CHECK)])
        folder = f"native-{label}"
        samples, receipt = carry.batch(folder, movie, job, play)
        assert samples["baseline"] == {f: pinned[f] for f in range(START, CHECK + 1)}
        receipt.pop("candidates")
        receipts[label] = receipt
        for name, observations in samples.items():
            if name == "baseline":
                continue
            row = schedules[name][1]
            pose, tiles = roots[label]
            for f, pad in enumerate(row["pads"], START + 1):
                pose = move(tiles, pose, pad)
                assert pose == observed(observations[f]), (name, f, pose, observed(observations[f]))
                assert observations[f][0x0E] == 8
            last = carry.pose(CHECK, observations[CHECK])
            filename = OUT / folder / "candidates" / f"{name}.fm2"
            assert carry.load(OUT / folder / "run.json")["candidate_sha256"][filename.name] == carry.digest(filename)
            candidates.append(dict(trial=name, root=label, support=carry.pose(row["frame"], observations[row["frame"]]),
                                   endpoint=last, path=str(filename.relative_to(OUT)), sha256=carry.digest(filename),
                                   model_updates=len(row["pads"])))
    assert sum(r["advances"] for r in receipts.values()) <= 30_000
    candidates.sort(key=lambda row: (row["endpoint"]["x"], row["endpoint"]["separation"]), reverse=True)
    return dict(receipts=receipts, candidates=candidates)


def pins(report, play):
    outcomes = report["candidates"]
    fastest = outcomes[0]
    improved = [r for r in outcomes if r["endpoint"]["x"] > 563.5 and r["endpoint"]["speed"] == 40]
    closest = max(improved or outcomes, key=lambda r: (r["endpoint"]["separation"], r["endpoint"]["x"]))
    candidates = {"best-pace": fastest}
    if closest != fastest:
        candidates["closer-camera"] = closest
    results = {}
    for label, selected in candidates.items():
        root, local = selected["root"], OUT / selected["path"]
        dest_movie = HERE / "candidates" / f"{label}.fm2"
        folder = OUT / f"pinned-{label}"
        if play and not (folder / "validation.json").exists():
            dest_movie.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(local, dest_movie)
            subprocess.run([sys.executable, "-B", str(VERIFY), "--movie", str(dest_movie), "--out", str(folder),
                            "--start", str(START), "--end", str(CHECK)], cwd=ROOT, check=True, stdout=sys.stderr)
        assert carry.digest(local) == carry.digest(dest_movie) == selected["sha256"]
        saved, trace = carry.pin_samples(dest_movie, folder)
        native_samples = {f: ram for episode, f, ram in carry.observed(OUT / f"native-{root}") if episode == selected["trial"]}
        assert saved == native_samples
        results[label] = dict(movie=str(dest_movie.relative_to(HERE)), trace_sha256=trace, matches=len(saved), **selected)
    return results


def compact(report):
    model = report["model"]
    model["roots"] = {name: {key: value for key, value in row.items() if key != "layers"}
                      for name, row in model["roots"].items()}
    for row in (*report["native"]["candidates"], *report["pins"].values()):
        for key in ("support", "endpoint"):
            row[key] = {field: row[key][field] for field in ("frame", "x", "speed", "force", "camera", "separation", "timer")}
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("check", "model", "native", "pin", "report"))
    args = parser.parse_args()
    roots, checked = controls()
    report = dict(controls=checked)
    if args.stage == "model":
        report["model"] = screen(roots)
    if args.stage in ("native", "pin", "report"):
        saved = carry.load(OUT / "model.json")
        assert checked == saved["controls"]
        report = saved
        replay = native(roots, report["model"], args.stage == "native")
        if args.stage in ("pin", "report"):
            report["pins"] = pins(replay, args.stage == "pin")
        report["native"] = replay
        if args.stage == "report":
            report = compact(report)
    print(json.dumps(report, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
