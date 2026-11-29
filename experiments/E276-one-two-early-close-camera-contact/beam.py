#!/usr/bin/env python3
"""Reuse the E099 beam from E227's pinned 1-2 wall contact."""

import argparse
import csv
from hashlib import sha256
from itertools import product
import json
import os
from pathlib import Path
import subprocess
import sys


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
LOCAL = ROOT / "local/experiments/E276"
OUT = LOCAL / "beam-001"
PARENT = ROOT / "experiments/E227-one-two-lower-seam/candidates/faster-lower-roof.fm2"
TRACE = ROOT / "local/experiments/E227/fceux-lower-roof-001/trace.csv"
WORKER = ROOT / "experiments/E099-one-two-wall-contact-search/search.lua"
PARENT_SHA = "95d9e5dfc33fcb0b9f69b0739692aea523a11533f34b87d0c512875e52b7f8d3"
TRACE_SHA = "54650730cd02df193127829ccd77b1c53d2fabf548a0618c5d4a896a6c71fb5d"
ROOT_SHA = "5454b100932d5469949c77625f086a784cbb04395bd6540286e6babc0f9250ca"
BRANCH, LAST, TAIL, WIDTH = 3571, 3602, 3662, 160
ACTIONS = sorted(sum(bits) for bits in product((0, 128), (0, 64), (0, 2), (0, 1)))
LIMIT = (LAST - BRANCH) * WIDTH * len(ACTIONS)
TOOLCHAIN = json.loads((ROOT / "toolchain.json").read_text())
sys.path.insert(0, str(ROOT / "scripts"))
from try_inputs import BUTTONS, edited_movie, lua_value, read_movie  # noqa: E402


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def read_rows(path):
    with path.open(newline="") as stream:
        return list(csv.DictReader(stream))


def state(frame, ram):
    x = 256 * ram[0x6D] + ram[0x86] + ram[0x400] / 256
    c = 256 * ram[0x71A] + ram[0x71C]
    return dict(frame=frame, x=x, y=ram[0xCE], speed=(ram[0x57] + 128) % 256 - 128,
                cache=ram[0x700], force=ram[0x705], camera=c, separation=int(x) - c,
                timer=ram[0x785], facing=ram[0x33], moving=ram[0x45], state=ram[0x1D])


def setup():
    validation = json.loads((TRACE.parent / "validation.json").read_text())
    assert digest(PARENT) == PARENT_SHA == validation["hashes"]["movie"]
    assert digest(TRACE) == TRACE_SHA == validation["trace_sha256"]
    assert validation["hashes"]["rom"] == TOOLCHAIN["baseline"]["rom_file_sha256"]
    assert validation["hashes"]["emulator"] == TOOLCHAIN["fceux"]["binary_sha256"]
    assert validation["status"] == "complete"
    anchor = {int(row["frame"]): bytes.fromhex(row["ram_hex"]) for row in read_rows(TRACE)
              if BRANCH <= int(row["frame"]) <= TAIL}
    assert list(anchor) == list(range(BRANCH, TAIL + 1))
    assert all(len(ram) == 2048 for ram in anchor.values())
    assert sha256(anchor[BRANCH]).hexdigest() == ROOT_SHA
    _, lines, indexes, inputs = read_movie(PARENT)
    assert all(row[0] == 0 and row[1] in ACTIONS for row in inputs[BRANCH:TAIL])
    return anchor, lines, indexes, inputs


def instrumented_worker():
    text = WORKER.read_text()
    changes = {
        "local initial = capture('')": """local initial = capture('')
local function verify_anchor(frame, bytes)
  local hex = (bytes:gsub('.', function(byte) return string.format('%02x', byte:byte()) end))
  assert(hex == job.anchor[frame], 'Pinned E227 RAM mismatch at '..frame)
end
verify_anchor(job.branch, initial.bytes)""",
        "  inherited[frame] = capture(path)": "  inherited[frame] = capture(path)\n  verify_anchor(frame, inherited[frame].bytes)",
        "  local best_top, best_deep, best_chamber": "  local best_top, best_deep, best_chamber, positive",
        "    if n.x > best then best,best_x = n.x,n end": """    if n.x > best then best,best_x = n.x,n end
    if not positive and n.y==64 and n.state==0 and n.speed>0 then positive=n end""",
        "  if job.target_chamber then\n    if best_top": "  if positive then save('positive',frame,1,positive) end\n  if job.target_chamber then\n    if best_top",
        "      local p = observation(suffix)": """      local p = observation(suffix)
      if frame==job.tail and active() then save('terminal',frame,index,p) end""",
    }
    for pattern, replacement in changes.items():
        assert text.count(pattern) == 1, pattern
        text = text.replace(pattern, replacement)
    return text


def run(anchor, inputs):
    rom = ROOT / TOOLCHAIN["baseline"]["local_rom_path"]
    runner = ROOT / TOOLCHAIN["nesl"]["executable_path"]
    assert digest(rom) == TOOLCHAIN["baseline"]["rom_file_sha256"]
    assert digest(runner) == "efb9b59a88e3069560c55b7dce8f0457346f0ea61de6cd2ee5ac5471f8196a71"
    OUT.mkdir(parents=True)
    worker = OUT / "observe.lua"
    worker.write_text(instrumented_worker())
    job = dict(rom=str(rom), out=str(OUT), inputs=inputs, branch=BRANCH, last=LAST, tail=TAIL,
               width=WIDTH, actions=ACTIONS, expansion_limit=LIMIT, target_height=64,
               target_separation=124, separation_weight=2, anchor={f: ram.hex() for f, ram in anchor.items()})
    config = OUT / "job.lua"
    config.write_text("return " + lua_value(job) + "\n")
    with (OUT / "runner.log").open("w") as stream:
        subprocess.run([str(runner), str(worker)], cwd=ROOT, stdout=stream, stderr=subprocess.STDOUT,
                       env=dict(os.environ, E099_INPUT_JOB=str(config)), timeout=450, check=True)
    expansions, controls = map(int, (OUT / "complete.txt").read_text().split())
    assert expansions <= LIMIT and controls == TAIL - BRANCH


def summary(row):
    result = {k: int(row[k]) for k in ("frame", "rank", "y", "speed", "vy", "state", "facing", "moving", "timer", "camera")}
    result.update(kind=row["kind"], x=float(row["x"]))
    result["separation"] = int(result["x"]) - result["camera"]
    return result


def qualifying(pose):
    return ((pose["y"], pose["state"], pose["speed"]) == (64, 0, 40) and
            (pose["separation"] <= 123 and pose["x"] >= 2808.9375 or
             pose["separation"] == 124 and pose["x"] >= 2809.375))


def inspect(anchor):
    expansions, controls = map(int, (OUT / "complete.txt").read_text().split())
    assert expansions <= LIMIT and controls == TAIL - BRANCH
    paths = read_rows(OUT / "paths.csv")
    layers = read_rows(OUT / "layers.csv")
    assert list(int(row["frame"]) for row in layers) == list(range(BRANCH + 1, LAST + 1))
    assert all(int(row["protected"]) == 1 and int(row["retained"]) <= WIDTH for row in layers)
    finalists = [(summary(row), row) for row in paths if row["kind"] == "terminal"]
    positives = [(summary(row), row) for row in paths if row["kind"] == "positive"]
    running = sorted(((p, r) for p, r in finalists if (p["y"], p["state"], p["speed"]) == (64, 0, 40)),
                     key=lambda item: (item[0]["separation"], -item[0]["x"]))
    baseline = state(TAIL, anchor[TAIL])
    baseline_positive = next(state(f, ram) for f, ram in anchor.items()
                             if (ram[0xCE], ram[0x1D]) == (64, 0) and 0 < ram[0x57] < 128)
    gates = [(p, r) for p, r in running if qualifying(p)]
    meaningful = [item for item in running if item[0]["separation"] < baseline["separation"]]
    earlier = [item for item in positives if item[0]["frame"] < baseline_positive["frame"]]
    result = dict(parent_sha256=PARENT_SHA, archive_sha256=TRACE_SHA, root_ram_sha256=ROOT_SHA,
                  worker_sha256=digest(WORKER), instrumented_worker_sha256=digest(OUT / "observe.lua"),
                  search=dict(expansions=expansions, restored_control_updates=controls,
                              full_archived_control_matches=len(anchor), finalists=int(layers[-1]["retained"]),
                              tail_updates=int(layers[-1]["retained"]) * (TAIL - LAST)),
                  baseline=baseline, baseline_positive=baseline_positive,
                  earliest_positive=positives[0][0] if positives else None,
                  terminal_live=len(finalists), running_y64=len(running),
                  best_by_separation=dict((str(p["separation"]), p) for p, _ in reversed(running)),
                  qualifying=[p for p, _ in gates],
                  outputs_sha256={path.name: digest(path) for path in sorted(OUT.glob("*.csv"))})
    return result, (gates or earlier or meaningful or [(None, None)])[0]


def export(row, lines, indexes):
    masks = bytes.fromhex(row["masks_hex"])
    assert len(masks) == int(row["frame"]) - BRANCH and all(mask in ACTIONS for mask in masks)
    edits = [dict(frame=f, length=1, buttons="".join(button if mask & (1 << (7 - bit)) else "."
                                                   for bit, button in enumerate(BUTTONS)))
             for f, mask in enumerate(masks, BRANCH + 1)]
    data = edited_movie(lines, indexes, dict(edits=edits))
    changed = data.splitlines(keepends=True)
    lo, hi = indexes[BRANCH], indexes[int(row["frame"]) - 1] + 1
    assert changed[:lo] == lines[:lo] and changed[hi:] == lines[hi:]
    for old, new in zip(lines[lo:hi], changed[lo:hi], strict=True):
        a, b = old.split(b"|"), new.split(b"|")
        assert a[:2] == b[:2] and a[3:] == b[3:]
    return data


def confirm(selected, movie_hash):
    folder = LOCAL / "fceux-selected-001"
    receipt = folder / "validation.json"
    if not receipt.exists():
        return None
    path = folder / "trace.csv"
    validation = json.loads(receipt.read_text())
    assert validation["status"] == "complete" and validation["trace_sha256"] == digest(path)
    assert validation["hashes"]["movie"] == movie_hash == digest(LOCAL / "selected.fm2")
    assert validation["hashes"]["emulator"] == TOOLCHAIN["fceux"]["binary_sha256"]
    assert validation["hashes"]["rom"] == TOOLCHAIN["baseline"]["rom_file_sha256"]
    frames = {int(row["frame"]): bytes.fromhex(row["ram_hex"]) for row in read_rows(path)}
    assert list(frames) == list(range(BRANCH, selected["frame"] + 1))
    assert sha256(frames[BRANCH]).hexdigest() == ROOT_SHA
    endpoint = state(selected["frame"], frames[selected["frame"]])
    assert all(endpoint[key] == selected[key] for key in endpoint if key in selected)
    assert ((frames[selected["frame"]][0x9F] + 128) % 256 - 128) == selected["vy"]
    first_positive = next((state(f, ram) for f, ram in frames.items()
                           if (ram[0xCE], ram[0x1D]) == (64, 0) and 0 < ram[0x57] < 128), None)
    first_timer_expiry = next((state(f, ram) for f, ram in frames.items() if ram[0x785] == 0), None)
    return dict(trace_sha256=digest(path), matched_endpoint=endpoint, first_positive=first_positive,
                first_timer_expiry=first_timer_expiry)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("check", "run", "report", "export"))
    args = parser.parse_args()
    anchor, lines, indexes, inputs = setup()
    if args.stage == "check":
        print(f"Pinned {len(anchor)} full-RAM E227 snapshots and the {LIMIT:,}-advance ceiling.")
        return
    if args.stage == "run":
        run(anchor, inputs)
    result, (selected, row) = inspect(anchor)
    if row:
        data = export(row, lines, indexes)
        movie_hash = sha256(data).hexdigest()
        result["selected"] = dict(pose=selected, movie_sha256=movie_hash)
        path = LOCAL / "selected.fm2"
        if args.stage == "export":
            if path.exists():
                assert path.read_bytes() == data
            else:
                path.write_bytes(data)
        verified = confirm(selected, movie_hash)
        if verified is not None:
            result["original_start_replay"] = verified
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
