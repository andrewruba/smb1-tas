#!/usr/bin/env python3
"""Compare controller inputs after the stock NES Super Mario Bros. bonus pipe."""

import argparse
from hashlib import sha256
from itertools import product
import json
import os
from pathlib import Path
import runpy
import subprocess


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
OUT = ROOT / "local/experiments/E171"
SUPPORT = ROOT / "experiments/E037-startup-input-beam"
MOVIE = ROOT / "experiments/E090-one-one-surface-lead/candidates/faster-surface-start.fm2"
WORKER = ROOT / "experiments/E104-one-one-opening/beam.lua"
BRANCH, END, WIDTH, QUOTA = 1048, 1086, 288, 108
SCORING = {"short": 2, "long": 5}
ACTIONS = sorted(sum(mask) for mask in product((0, 128), (0, 64), (0, 32), (0, 2), (0, 1)))
MAXIMUM = (END - BRANCH) * WIDTH * len(ACTIONS)


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("style", nargs="?", choices=SCORING)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    if args.style is None and not args.check:
        parser.error("select short or long, or use --check")

    prior = runpy.run_path(str(SUPPORT / "search.py"))
    harness = prior["h"]
    _, lines, indices, inputs = harness.read_movie(MOVIE)
    assert digest(MOVIE) == "31eb15d1049b77037f865c260caebc43293b5061f0e8f25aa1c4b014ed250efd"
    assert digest(WORKER) == "fa529466546d3ff693f35562a8b0fd08f8e384f8972d6f8e0559614fa9629f67"
    assert all(command == 0 and pad in ACTIONS for command, pad, _ in inputs[BRANCH:END])
    assert MAXIMUM == 350208
    fields = json.loads((SUPPORT / "plan.json").read_text())["bucket_fields"]
    addresses = [address for field, address in fields.items() if field != "saved_pad"]
    toolchain = json.loads((ROOT / "toolchain.json").read_text())
    rom = ROOT / toolchain["baseline"]["local_rom_path"]
    runner = ROOT / toolchain["nesl"]["executable_path"]
    assert digest(rom) == harness.ROM_SHA256 == toolchain["baseline"]["rom_file_sha256"]
    if args.check:
        print(f"Stock NES 1-1, {len(ACTIONS)} masks, width {WIDTH}, {MAXIMUM} updates per arm. No playback.")
        return

    out = OUT / f"{args.style}-001"
    out.mkdir(parents=True, exist_ok=False)
    job = dict(rom=str(rom), out=str(out), inputs=inputs, branch=BRANCH, last=END,
               actions=ACTIONS, width=WIDTH, quota=QUOTA, speed_weight=SCORING[args.style],
               keep=36, maximum_expansions=MAXIMUM, bucket_addresses=addresses)
    path = out / "job.lua"
    path.write_text("return " + harness.lua_value(job) + "\n")
    report = dict(status="running", source=harness.git_provenance(),
                  hashes={name: digest(file) for name, file in dict(movie=MOVIE, rom=rom,
                          runner=runner, driver=Path(__file__), worker=WORKER, job=path).items()})
    summary = out / "run.json"
    summary.write_text(json.dumps(report, indent=2) + "\n")
    try:
        with (out / "run.log").open("w") as log:
            subprocess.run([str(runner), str(WORKER)], cwd=ROOT,
                           env=dict(os.environ, SMB1_E104_JOB=str(path)), stdout=log,
                           stderr=subprocess.STDOUT, check=True, timeout=480)
        updates, baseline, best = (out / "complete.txt").read_text().splitlines()
        assert int(updates) <= MAXIMUM and float(baseline) == 2669.0625
        movies = prior["export_paths"](out, {"branch": BRANCH}, lines, indices, ACTIONS)
        report.update(status="complete", updates=int(updates), baseline_x=float(baseline),
                      best_retained_x=float(best), candidate_sha256=movies,
                      outputs_sha256={file.name: digest(file) for file in out.glob("*.csv")})
        print(f"{updates} stock NES controller updates. Parent X{baseline}, retained X{best}.")
    except Exception as error:
        report.update(status="failed", error=str(error))
        raise
    finally:
        summary.write_text(json.dumps(report, indent=2) + "\n")


if __name__ == "__main__":
    main()
