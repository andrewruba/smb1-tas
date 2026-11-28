#!/usr/bin/env python3
"""Run the fixed World 1-2 lift, ceiling and pipe comparisons."""

import argparse
import csv
import hashlib
from itertools import groupby, product
import json
from pathlib import Path
import subprocess
import sys


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
OUT = ROOT / "local/experiments/E225"
sys.path.insert(0, str(ROOT / "scripts"))
import try_inputs_v2 as harness  # noqa: E402
from try_inputs import read_movie  # noqa: E402


BRANCH, ROOF, RETURN_END = 3506, 3662, 4010
PARENT = ROOT / "experiments/E184-one-two-entrance-acceleration/candidates/startup-floor-composite.fm2"
E100 = ROOT / "experiments/E100-one-two-running-roof-hop/candidates"
CEILING_TAILS = {"early": E100 / "early-upper-entry.fm2", "roof": E100 / "best-roof-approach.fm2"}
RETURN_TAILS = {
    "tie": ROOT / "experiments/E087-one-two-early-seam-rebound/candidates/full-run-tie.fm2",
    "activation": ROOT / "experiments/E188-one-two-roof-launch/candidates/activation-leader.fm2",
}
ROOM = {"0x075f": 0, "0x075c": 1, "0x0770": 1, "0x0772": 3,
        "0x000e": 8, "0x074e": 2, "0x00b5": 1}
WORLD_FOUR = {"0x075f": 3, "0x075c": 0, "0x0770": 1, "0x0772": 3}


def check_pins():
    pins = json.loads((HERE / "definition.json").read_text())["sha256"]
    for path, expected in pins.items():
        assert harness.sha(ROOT / path) == expected, path
    trace = ROOT / "local/experiments/E184/composite-fceux-001/trace.csv"
    with trace.open(newline="") as stream:
        start = next(bytes.fromhex(row["ram_hex"]) for row in csv.DictReader(stream)
                     if int(row["frame"]) == BRANCH)
    assert all(start[int(addr, 16)] == value for addr, value in ROOM.items())
    assert (start[0x6D], start[0x86], start[0x400], start[0xCE], start[0x1D], start[0x57],
            start[0x700], start[0x705]) == (9, 214, 0, 148, 0, 40, 40, 168)


def movie_masks(path):
    _, lines, indices, _ = read_movie(path)
    return tuple(lines[index].split(b"|")[2].decode("ascii").replace(" ", ".") for index in indices)


def edits(first, masks):
    for buttons, group in groupby(masks):
        length = sum(1 for _ in group)
        yield {"frame": first, "length": length, "buttons": buttons}
        first += length


def window(first, last):
    return {"start_frame": first, "end_frame": last}


def event(name, first, last, when, kind="diagnostic"):
    return {"id": name, "kind": kind, **window(first, last), "when": when}


def config(branch, end, trials, milestones, windows):
    return {"schema_version": 2, "branch_frame": branch, "end_frame": end, "trials": trials,
            "milestones": milestones, "references": {}, "continuations": [], "trace_windows": windows,
            "watches": {"warp-control": "0x06d6"},
            "limits": {"max_episodes": len(trials) + 1,
                       "max_emulated_frames": branch + (len(trials) + 2) * (end - branch)}}


def scout_masks(opening, tail):
    for frame in range(BRANCH + 1, ROOF + 1):
        if frame >= 3571:
            yield tail[frame]
            continue
        if opening == "direct":
            direction = ".L" if 3562 <= frame <= 3564 else "R."
            jump = 3544 <= frame <= 3567
        else:
            if 3510 <= frame <= 3513 or 3550 <= frame <= 3553:
                direction = ".."
            else:
                direction = ".L" if 3558 <= frame <= 3561 else "R."
            jump = 3543 <= frame <= 3565
        yield direction + "....B" + ("A" if frame == 3507 or jump else ".")


def scout_config():
    tails = {name: movie_masks(path) for name, path in CEILING_TAILS.items()}
    trials = [{"id": f"{opening}-{name}", "edits": list(edits(BRANCH + 1, scout_masks(opening, tail)))}
              for opening, (name, tail) in product(("direct", "matched"), tails.items())]
    support = {**ROOM, "0x001d": 0, "0x006d": 10}
    milestones = [
        event("chamber-floor", 3520, 3549, {**support, "0x00ce": 128, "0x0057": 40}),
        event("running-seam", 3568, 3580, {**support, "0x00ce": 48, "0x0086": {"min": 116, "max": 131},
                                          "0x0700": {"min": 28, "max": 40}}),
        event("ceiling-floor", 3571, 3604, {**support, "0x00ce": 32}),
        event("wall-crossing", 3570, ROOF, {**ROOM, "0x006d": 10, "0x0086": {"min": 128, "max": 255}}),
    ]
    windows = [window(3506, 3526), window(3541, 3547), window(3566, 3607), window(3655, ROOF)]
    return config(BRANCH, ROOF, trials, milestones, windows)


def qualifies(b):
    if not all(b[int(addr, 16)] == value for addr, value in ROOM.items()):
        return False
    thresholds = {32: (2806 * 16 + 3, 2676), 59: (2830 * 16 + 6, 2700), 64: (2830 * 16 + 6, 2700)}
    if b[0xCE] not in thresholds or not 24 <= b[0x57] <= 40:
        return False
    target_x, target_camera = thresholds[b[0xCE]]
    x = b[0x6D] * 4096 + b[0x86] * 16 + b[0x400] // 16
    camera = b[0x71A] * 256 + b[0x71C]
    return x >= target_x and camera >= target_camera and (x, camera) != (target_x, target_camera)


def check_qualifier(movie):
    scout = OUT / "scout-001"
    assert movie.parent == scout / "candidates", "Use an exact E225 scout export"
    trace = scout / "trace.csv"
    manifest = json.loads((scout / "run.json").read_text())
    assert manifest["status"] == "complete" and harness.sha(trace) == manifest["outputs_sha256"][trace.name]
    plan = scout_config()
    assert manifest["config"] == plan
    assert movie.stem in {trial["id"] for trial in plan["trials"]}
    _, lines, indices, _ = read_movie(PARENT)
    assert movie.read_bytes() == harness.exports(plan, lines, indices)[movie.stem]
    with trace.open(newline="") as stream:
        samples = [bytes.fromhex(row["ram_hex"]) for row in csv.DictReader(stream)
                   if row["episode_id"] == movie.stem and int(row["frame"]) == ROOF]
    assert len(samples) == 1 and qualifies(samples[0]), "The saved roof observation does not qualify"


def timing_masks(tail, shift, latch):
    for frame in range(ROOF + 1, 3779):
        mask = tail[frame + shift - 1]
        yield "..D....." if frame == latch else mask[:2] + "." + mask[3:]


def timing_config():
    tails = {name: movie_masks(path) for name, path in RETURN_TAILS.items()}
    trials = [{"id": f"{name}-shift{shift}-down{latch}",
               "edits": list(edits(ROOF + 1, timing_masks(tail, shift, latch)))}
              for (name, tail), shift, latch in product(tails.items(), (0, 1), (3758, 3766))]
    milestones = [
        event("warp-four", 3680, 3778, {**ROOM, "0x06d6": 4}),
        event("world-four-pipe", 3758, 3778,
              {**WORLD_FOUR, "0x000e": 3, "0x074e": 2, "0x0750": 34, "0x0751": 0}),
        event("world-four-playable", 3920, RETURN_END,
              {**WORLD_FOUR, "0x000e": 8, "0x074e": 1, "0x0750": 194, "0x0751": 6}, "section"),
    ]
    return config(ROOF, RETURN_END, trials, milestones,
                  [window(ROOF, 3709), window(3720, 3778), window(3958, 3982)])


def check_configs(plan, movie):
    data, lines, indices, inputs = read_movie(movie)
    header_rows = len(lines) - len(indices)
    job = harness.validate_config(plan, inputs)
    exported = harness.exports(plan, lines, indices)
    for name, candidate in exported.items():
        rows = candidate.splitlines(keepends=True)
        assert len(rows) == len(lines), name
        assert all(rows[index] == lines[index] for index in range(header_rows)), name
        for frame, index in enumerate(indices, 1):
            if frame <= plan["branch_frame"] or frame > plan["end_frame"]:
                assert rows[index] == lines[index], (name, frame)
            else:
                old_fields, new_fields = lines[index].split(b"|"), rows[index].split(b"|")
                assert old_fields[:2] == new_fields[:2] and old_fields[3:] == new_fields[3:], (name, frame)
    assert exported["baseline"] == data and len(set(exported.values())) == len(exported)
    return job["bounds"]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=("scout", "timing"))
    parser.add_argument("movie", nargs="?", type=Path)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    check_pins()
    if args.mode == "scout":
        if args.movie is not None:
            parser.error("scout uses the pinned E184 movie")
        movie, plan, label = PARENT, scout_config(), "scout"
    else:
        if args.movie is None:
            parser.error("timing requires a qualifying E225 scout FM2")
        movie = args.movie.resolve()
        check_qualifier(movie)
        plan, label = timing_config(), f"timing-{movie.stem}"
    bounds = check_configs(plan, movie)
    config_data = (json.dumps(plan, indent=2) + "\n").encode()
    if args.check:
        print(json.dumps({"bounds": bounds, "config_sha256": hashlib.sha256(config_data).hexdigest(),
                          "emulation": False}, indent=2))
        return
    OUT.mkdir(parents=True, exist_ok=True)
    path = OUT / f"{label}.json"
    path.write_bytes(config_data)
    subprocess.run([sys.executable, "-B", str(ROOT / "scripts/try_inputs_v2.py"), "--config", str(path),
                    "--movie", str(movie), "--out", str(OUT / f"{label}-001")], cwd=ROOT, check=True)


if __name__ == "__main__":
    main()
