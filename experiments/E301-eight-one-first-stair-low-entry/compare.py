#!/usr/bin/env python3
"""Replay and compare the committed 8-1 first-gap controller histories."""

import argparse
from collections import Counter
import csv
from hashlib import file_digest
from itertools import product
import json
from pathlib import Path
import subprocess
import sys


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
MOVIE = ROOT / "movies/reference/happylee-smb-warps-1715M.fm2"
VERIFIER = ROOT / "experiments/E105-eight-four-nearer-fish/verify.py"
COLUMNS = ROOT / "local/experiments/E025/fresh-r000-001/columns.csv"
BASELINE = ROOT / "local/experiments/E017/physics-baseline-001/trace.csv"
WORK = ROOT / "local/experiments/E301"
FIRST, BRANCH, LAST = 10217, 10218, 10256
RB, LB, NEUTRAL = b"R.....B.", b".L....B.", b"........"
HISTORIES = {
    "pipe-runoff": [(10219, 10256, RB)],
    "legal-height": [(10219, 10219, LB), (10220, 10227, NEUTRAL), (10228, 10256, RB)],
    "first-side": [(10219, 10219, RB), (10220, 10236, LB), (10237, 10238, NEUTRAL), (10239, 10256, RB)],
}
PADS = {RB: 65, LB: 66, NEUTRAL: 0}
FOOT_POSITION, HEAD_POSITION = 5748, 5752

sys.path.insert(0, str(ROOT / "experiments/E127-one-one-flag-contact-model"))
import screen  # noqa: E402


def digest(path):
    with path.open("rb") as stream:
        return file_digest(stream, "sha256").hexdigest()


def rows(path):
    with path.open(newline="") as stream:
        yield from csv.DictReader(stream)


def inputs(name):
    result = {frame: mask for first, last, mask in HISTORIES[name] for frame in range(first, last + 1)}
    assert list(result) == list(range(BRANCH + 1, LAST + 1))
    return result


def movie_bytes(name):
    original = MOVIE.read_bytes()
    schedule = inputs(name)
    lines = original.splitlines(keepends=True)
    frame = 0
    for index, line in enumerate(lines):
        if not line.startswith(b"|"):
            continue
        frame += 1
        if frame in schedule:
            fields = line.split(b"|")
            assert len(fields[2]) == 8
            fields[2] = schedule[frame]
            lines[index] = b"|".join(fields)
    assert frame >= LAST
    return b"".join(lines)


def movie_path(name):
    return WORK / f"{name}.fm2"


def replay(name):
    WORK.mkdir(parents=True, exist_ok=True)
    movie = movie_path(name)
    movie.write_bytes(movie_bytes(name))
    subprocess.run([sys.executable, "-B", str(VERIFIER), "--movie", str(movie),
                    "--out", str(WORK / f"fceux-{name}"), "--start", str(FIRST),
                    "--end", str(LAST)], cwd=ROOT, check=True)


def terrain():
    geometry = {int(row["world_column"]) * 16: bytes.fromhex(row["tiles_hex"])
                for row in rows(COLUMNS) if row["visit"] == "11"}
    assert geometry[5728][11:] == bytes.fromhex("5454")
    assert geometry[5744] == bytes(13)
    assert geometry[5760][9:] == bytes.fromhex("61615454")

    def tile(x, y):
        return geometry.get(x // 16 * 16, bytes(13))[y // 16 - 2] if 32 <= y < 240 else 0

    screen.tile = tile


def snapshot(frame, ram):
    return dict(frame=frame, x=ram[0x6D] * 256 + ram[0x86] + ram[0x400] / 256,
                y=ram[0xCE], y_high=ram[0xB5], state=ram[0x1D], engine=ram[0x0E],
                vx=screen.signed(ram[0x57]), cache=ram[0x700], side=ram[0x490],
                vy=screen.signed(ram[0x9F]), y_force=ram[0x433], y_fraction=ram[0x416],
                fall=ram[0x70A], facing=ram[0x33], moving=ram[0x45])


def bounds():
    ranges = {}
    for gravity in (96, 112, 144):
        first, count = Counter(), Counter()
        for fraction in range(256):
            pose = (176, 0, 0, fraction)
            height = []
            while pose[0] < 192:
                pose = screen.move_y(*pose, gravity)
                height.append(pose[0])
            first[next(i for i, y in enumerate(height, 1) if 181 <= y < 192)] += 1
            count[sum(181 <= y < 192 for y in height)] += 1
        ranges[gravity] = dict(first_invalid=dict(sorted(first.items())), count=dict(sorted(count.items())))
    assert min(min(row["first_invalid"]) for row in ranges.values()) == 5
    max_terminal_samples = max(sum(181 <= y < 192 for y in range(offset, 192, 4))
                               for offset in range(177, 181))
    assert max_terminal_samples == 3
    first_max = 5746.9375 + 2.5 - 1
    before_side = first_max + max_terminal_samples - 1 + 0.125
    return dict(step_off=ranges, first_contact_raw_minimum=33,
                minimum_distance_before_contact=sum(range(25, 32, 2)) / 16,
                available_distance=5746.9375 - 5741,
                terminal_invalid_updates=max_terminal_samples,
                terminal_upper_x_before_landing_side=before_side,
                terminal_head_gap=HEAD_POSITION - before_side)


def baseline_pose(row):
    x = int(row["x_page"]) * 4096 + int(row["x"]) * 16 + int(row["x_sub"]) // 16
    h = screen.Horizontal(x, screen.signed(int(row["x_speed"])), int(row["x_force"]),
                          int(row["x_absolute"]), int(row["moving"]), int(row["facing"]),
                          int(row["collision"]), int(row["state"]), int(row["running_speed"]),
                          int(row["running_timer"]))
    return screen.Pose(h, int(row["y"]), screen.signed(int(row["y_speed"])), int(row["y_fraction"]),
                       int(row["y_dummy"]), int(row["vertical_force"]), 144, 144,
                       bool(int(row["previous_ab"]) & 128))


def movement_fields(pose):
    return pose.movement, pose.y, pose.y_speed, pose.y_force, pose.y_fraction


def stock_control():
    archive = {int(row["frame"]): row for row in rows(BASELINE) if BRANCH <= int(row["frame"]) <= 10240}
    root = current = baseline_pose(archive[BRANCH])
    count = 0
    for frame in range(BRANCH + 1, 10241):
        current, _ = screen.step(current, int(archive[frame]["saved_pad"]))
        expected = baseline_pose(archive[frame])
        assert movement_fields(current) == movement_fields(expected), (frame, current, expected)
        count += 1
    return root, count


def model():
    terrain()
    root, stock_updates = stock_control()
    histories, catches, best = 0, 0, {}
    for left, length, coast, coast_pad in product(range(10219, 10240), range(1, 23), range(9), (0, 64)):
        current = root
        histories += 1
        for frame in range(10219, 10315):
            pad = 66 if left <= frame < left + length else coast_pad if left + length <= frame < left + length + coast else 65
            current, _ = screen.step(current, pad)
            x = current.movement.x16 / 16
            if not 5700 <= x < 5778 or current.y >= 207:
                break
            if current.movement.state == 0 and current.y == 192:
                catches += 1
                break
            band = "legal_height" if 192 <= current.y <= 196 else "invalid_foot" if 181 <= current.y <= 191 else None
            if band and (band not in best or x > best[band]["x"]):
                best[band] = dict(frame=frame, x=x, y=current.y, left_start=left, left_length=length,
                                  coast=coast, coast_pad=coast_pad)
    return dict(histories=histories, lower_supports=catches, stock_model_updates=stock_updates, best=best)


def local_match(before, after, pad):
    current = screen.pose(before)
    predicted, _ = screen.step(current, PADS[pad])
    observed = screen.pose(after)
    fields = ("movement", "y", "y_speed", "y_force", "y_fraction")
    return {field: [str(getattr(predicted, field)), str(getattr(observed, field))]
            for field in fields if getattr(predicted, field) != getattr(observed, field)}


def report():
    terrain()
    runtime = json.loads((ROOT / "toolchain.json").read_text())
    parent = digest(MOVIE)
    assert parent == runtime["baseline"]["movie_sha256"]
    _, stock_updates = stock_control()
    output = dict(parent_sha256=parent, columns_sha256=digest(COLUMNS),
                  baseline_trace_sha256=digest(BASELINE), stock_model_updates=stock_updates,
                  bounds=bounds(), histories={})
    prefix, outcomes = None, output["histories"]
    for name in HISTORIES:
        folder = WORK / f"fceux-{name}"
        trace = folder / "trace.csv"
        identity = json.loads((folder / "validation.json").read_text())
        assert identity["status"] == "complete" and digest(trace) == identity["trace_sha256"]
        assert identity["hashes"]["movie"] == digest(movie_path(name))
        assert identity["hashes"]["rom"] == runtime["baseline"]["rom_file_sha256"]
        assert identity["hashes"]["emulator"] == runtime["fceux"]["binary_sha256"]
        assert movie_path(name).read_bytes() == movie_bytes(name)
        samples = {int(row["frame"]): bytes.fromhex(row["ram_hex"]) for row in rows(trace)}
        assert list(samples) == list(range(FIRST, LAST + 1))
        if prefix is None:
            prefix = (samples[FIRST], samples[BRANCH])
        assert prefix == (samples[FIRST], samples[BRANCH])
        poses = {frame: snapshot(frame, ram) for frame, ram in samples.items()}
        limited = [p for p in poses.values() if p["y_high"] == 1 and 192 <= p["y"] <= 196]
        side = [p for p in poses.values() if p["state"] in (1, 2) and p["side"] == 254 and p["x"] >= 5746]
        lower = [p for p in poses.values() if p["state"] == 0 and p["y_high"] == 1 and p["y"] == 192]
        matches, differences = 0, {}
        for frame, pad in inputs(name).items():
            if not all(p["engine"] == 8 and p["y_high"] == 1 and p["y"] < 207
                       for p in (poses[frame - 1], poses[frame])):
                continue
            difference = local_match(samples[frame - 1], samples[frame], pad)
            if difference:
                differences[frame] = difference
            else:
                matches += 1
        outcome = dict(movie_sha256=identity["hashes"]["movie"], trace_sha256=digest(trace),
                       model_updates=matches, model_differences=differences,
                       first_side=next(iter(side), None),
                       best_192_to_196=max(limited, key=lambda p: p["x"], default=None),
                       lower_support=lower, final=poses[LAST])
        outcomes[name] = outcome

    assert prefix is not None
    output["verified_root"] = snapshot(BRANCH, prefix[1])
    return output


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=("model", "replay", "report"))
    parser.add_argument("case", nargs="?", choices=tuple(HISTORIES))
    args = parser.parse_args()
    if args.action == "replay":
        for name in (args.case,) if args.case else HISTORIES:
            replay(name)
    elif args.action == "report":
        if args.case:
            parser.error("report compares all three histories")
        print(json.dumps(report(), indent=2))
    else:
        if args.case:
            parser.error("model takes no case")
        print(json.dumps(model(), indent=2))


if __name__ == "__main__":
    main()
