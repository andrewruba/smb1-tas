#!/usr/bin/env python3
"""Run a bounded native NES route search with a joint camera and return ranking."""

import argparse
import csv
from itertools import product
import json
import os
from pathlib import Path
import struct
import subprocess
import sys


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
OUT = ROOT / "local/experiments/E212"
sys.path.insert(0, str(ROOT / "scripts"))
import try_inputs as h


BRANCH, DEADLINE, LAST, TRANSITION = 16459, 16548, 16550, 16730
WIDTH, QUOTA, KEEP, OWED = 384, 24, 32, 109
ACTIONS = sorted(sum(parts) for parts in product((0, 1), (0, 2), (0, 32), (0, 64), (0, 128)))
PARENT = "movies/reference/happylee-smb-warps-1715M.fm2"
ANCHORS = {
    "stock": (PARENT, "66f28af696f95f642ae962829d51a4d7071ee3255cf39b277c84c6f3ff6e191b"),
    "early-floor": ("experiments/E198-eight-four-east-lip-drop/candidates/earliest-floor.fm2",
                    "d22336e4fd1ee9b48b1791af6e2626721eedf3ef53e927d3d6bb42fc7080e5a5"),
    "east-lip": ("experiments/E198-eight-four-east-lip-drop/candidates/projected-lead.fm2",
                  "3066aaf6540120187864ef9297480fc81e978aa3f6e3e7e8586931a7af670707"),
    "ground-recross": ("experiments/E106-eight-four-repeated-recross/candidates/grounded-recross.fm2",
                       "4e140d3369a1a77f09d69f521f76b0c5609d0b91540ca6e0e6ae5e0c8a5e3441"),
    "air-recross": ("experiments/E133-eight-four-airborne-camera-recross/candidates/airborne-recross.fm2",
                    "cb8d81755aec807b93fa725a2c5ebabdf4cddd03f92ca8442d5f5fb91c5b79be"),
    "short-hop": ("experiments/E173-eight-four-turn-ground-prep/candidates/four-update-frontier.fm2",
                  "59facdc3aa4ea8deed0d55daf6456569ed53e62f57a85c79c4dd273a29722602"),
    "near-return": ("experiments/E120-eight-four-short-hop-brake/candidates/closest-return.fm2",
                    "85c19b024f7a98fe2774dc46a3a04d0ff97fee65f82a392f537b94a111a9634e"),
}
EXTRA_FIELDS = [0x0706, 0x0708, 0x0755, 0x07A8, 0x07A9]
KNOWN_TRACE = ROOT / "local/experiments/E025/fresh-r000-001"


def digest(path):
    return h.digest(path.read_bytes())


def rows(path):
    with path.open(newline="") as stream:
        yield from csv.DictReader(stream)


def setup():
    _, lines, indices, inputs = h.read_movie(ROOT / PARENT)
    tools = json.loads((ROOT / "toolchain.json").read_text())
    rom = ROOT / tools["baseline"]["local_rom_path"]
    runner = ROOT / tools["nesl"]["executable_path"]
    assert digest(rom) == h.ROM_SHA256 == tools["baseline"]["rom_file_sha256"]
    assert digest(runner) == "efb9b59a88e3069560c55b7dce8f0457346f0ea61de6cd2ee5ac5471f8196a71"
    previous = json.loads((ROOT / "experiments/E039-turnback-input-beam/plan.json").read_text())
    assert ACTIONS == previous["actions"] and len(ACTIONS) == 32
    assert (LAST - BRANCH) * WIDTH * len(ACTIONS) == 1_118_208
    anchors = []
    for name, (movie, pin) in ANCHORS.items():
        path = ROOT / movie
        assert digest(path) == pin
        candidate = h.read_movie(path)[3]
        assert candidate[:BRANCH] == inputs[:BRANCH]
        for original, changed in zip(inputs[BRANCH:TRANSITION], candidate[BRANCH:TRANSITION], strict=True):
            assert (original[0], original[2]) == (changed[0], changed[2])
        masks = {frame: candidate[frame - 1][1] for frame in range(BRANCH + 1, TRANSITION + 1)}
        assert all(masks[frame] in ACTIONS for frame in range(BRANCH + 1, LAST + 1))
        anchors.append(dict(id=name, masks=masks))
    trace = KNOWN_TRACE / "trace.csv"
    report = json.loads((KNOWN_TRACE / "validation.json").read_text())
    assert report["status"] == "complete" and report["output_sha256"][trace.name] == digest(trace)
    assert report["hashes"]["emulator"] == tools["fceux"]["binary_sha256"]
    assert report["hashes"]["movie"] == ANCHORS["stock"][1]
    root = next(row for row in rows(trace) if int(row["frame"]) == BRANCH)
    assert tuple(int(root[key]) for key in ("x_page", "x", "x_sub", "speed", "y", "camera_page", "camera_x")) == (
        13, 20, 64, 40, 128, 12, 164)
    addresses = sorted(set(previous["bucket_fields"].values()) | set(EXTRA_FIELDS))
    job = dict(rom=str(rom), inputs=inputs, anchors=anchors, branch=BRANCH, last=LAST, deadline=DEADLINE,
               transition=TRANSITION, width=WIDTH, quota=QUOTA, actions=ACTIONS, keep=KEEP, max_owed=OWED,
               bucket_addresses=addresses, maximum=(LAST - BRANCH) * WIDTH * len(ACTIONS))
    return runner, lines, indices, job


def check_ranks(path):
    with path.open("rb") as stream:
        def value(remaining, owed, speed, fraction):
            position = (((remaining * (OWED + 1) + owed) * 81 + speed + 40) * 16 + fraction) * 2
            stream.seek(position)
            return struct.unpack("<h", stream.read(2))[0]
        assert value(0, 1, 0, 15) == 30_000
        assert value(1, 1, 0, 15) == 1
        assert value(2, 1, 0, 15) == -1
        assert value(1, 0, -40, 0) == -40
        assert value(2, 0, -40, 0) == -80


def collect(out, lines, indices):
    expanded, entries, water_entries, selected, best = map(int, (out / "complete.txt").read_text().split())
    layers = list(rows(out / "layers.csv"))
    assert int(layers[-1]["frame"]) == LAST and int(layers[-1]["expansions"]) == expanded
    assert all(int(row["beam"]) <= WIDTH for row in layers)
    assert sum(1 for _ in rows(out / "entries.csv")) == entries
    continuations = list(rows(out / "continuations.csv"))
    assert len(continuations) == selected <= KEEP
    assert min((int(row["water"]) for row in continuations if row["water"]), default=0) == best
    controls = list(rows(out / "controls.csv"))
    assert [row["anchor_id"] for row in controls] == list(ANCHORS)
    assert (controls[0]["pipe"], controls[0]["water"]) == ("16549", "16719")
    directory = out / "candidates"
    directory.mkdir()
    paths = []
    for row in rows(out / "paths.csv"):
        masks = bytes.fromhex(row["masks_hex"])
        assert len(masks) == int(row["frame"]) - BRANCH and all(mask in ACTIONS for mask in masks)
        name = f"{row['kind']}-{row['frame']}-{row['rank']}.fm2"
        edits = [dict(frame=frame, length=1, buttons="".join(
            char if mask & (1 << (7 - index)) else "." for index, char in enumerate(h.BUTTONS)))
            for frame, mask in enumerate(masks, BRANCH + 1)]
        movie = h.edited_movie(lines, indices, dict(edits=edits))
        (directory / name).write_bytes(movie)
        paths.append({"movie": name, "sha256": h.digest(movie),
                      **{key: row[key] for key in ("kind", "rank", "frame", "x", "y", "speed", "camera", "recross")}})
    return dict(expanded=expanded, entries=entries, water_entries=water_entries, selected=selected, best=best,
                controls=controls, continuations=continuations, paths=paths,
                output_sha256={p.name: digest(p) for p in sorted(out.glob("*.csv"))})


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--check", action="store_true")
    mode.add_argument("--run", action="store_true")
    parser.add_argument("--attempt", type=int, default=1)
    args = parser.parse_args()
    runner, lines, indices, job = setup()
    if args.check:
        print(f"E212 preflight matches {len(ANCHORS)} exact original-start anchors; ceiling {job['maximum']:,}.")
        return
    assert 1 <= args.attempt <= 9
    out = OUT / f"turn-{args.attempt:03d}"
    out.mkdir(parents=True, exist_ok=False)
    ranker, table = out / "rank", out / "ranks.bin"
    subprocess.run(["/usr/bin/clang++", "-std=c++17", "-O3", "-Wall", "-Wextra", "-Werror", str(HERE / "rank.cpp"),
                    "-o", str(ranker)], cwd=ROOT, check=True)
    subprocess.run([str(ranker), str(DEADLINE - BRANCH), str(OWED), str(table)], cwd=ROOT, check=True)
    check_ranks(table)
    job.update(out=str(out), ranks=str(table))
    job_path = out / "job.lua"
    job_path.write_text("return " + h.lua_value(job) + "\n")
    worker = HERE / "search.lua"
    source = h.git_provenance()
    manifest = out / "run.json"
    report = dict(status="running", source=source, rank_sha256=digest(table), worker_sha256=digest(worker),
                  ranker_source_sha256=digest(HERE / "rank.cpp"), started_at=h.now())
    manifest.write_text(json.dumps(report, indent=2) + "\n")
    try:
        with (out / "runner.log").open("w") as log:
            subprocess.run([str(runner), str(worker)], cwd=ROOT, env=dict(os.environ, SMB1_E212_JOB=str(job_path)),
                           stdout=log, stderr=subprocess.STDOUT, check=True, timeout=900)
        result = collect(out, lines, indices)
        report.update(status="complete", **result)
        print({key: result[key] for key in ("expanded", "entries", "water_entries", "selected", "best")})
    except Exception as error:
        report.update(status="failed", error=str(error))
        raise
    finally:
        manifest.write_text(json.dumps(report, indent=2) + "\n")


if __name__ == "__main__":
    main()
