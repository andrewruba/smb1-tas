#!/usr/bin/env python3
"""Evaluate controller openings in the original NES Super Mario Bros. 1-1."""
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
OUT = ROOT / "local/experiments/E104"
PREVIOUS = ROOT / "experiments/E037-startup-input-beam"
R000 = ROOT / "movies/reference/happylee-smb-warps-1715M.fm2"
R000_SHA256 = "66f28af696f95f642ae962829d51a4d7071ee3255cf39b277c84c6f3ff6e191b"
BRANCH, LAST, WIDTH, QUOTA = 196, 240, 256, 96
ACTIONS = sorted(sum(mask) for mask in product((0, 128), (0, 64), (0, 32), (0, 2), (0, 1)))
MAXIMUM = (LAST - BRANCH) * WIDTH * len(ACTIONS)


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    prior = runpy.run_path(str(PREVIOUS / "search.py"))
    h = prior["h"]
    _, lines, indices, inputs = h.read_movie(R000)
    assert digest(R000) == R000_SHA256
    assert all(not row[0] and row[1] in ACTIONS for row in inputs[BRANCH:LAST])
    old_plan = json.loads((PREVIOUS / "plan.json").read_text())
    bucket = {key: address for key, address in old_plan["bucket_fields"].items() if key != "saved_pad"}
    toolchain = json.loads((ROOT / "toolchain.json").read_text())
    rom = ROOT / toolchain["baseline"]["local_rom_path"]
    runner = ROOT / toolchain["nesl"]["executable_path"]
    worker = HERE / "beam.lua"
    assert digest(rom) == h.ROM_SHA256 == toolchain["baseline"]["rom_file_sha256"]
    assert MAXIMUM == 360448
    if args.check:
        print(f"{len(ACTIONS)} controller masks, width {WIDTH}, at most {MAXIMUM} adaptive advances.")
        return

    out = OUT / "beam-001"
    out.mkdir(parents=True, exist_ok=False)
    job = dict(rom=str(rom), out=str(out), inputs=inputs, branch=BRANCH, last=LAST,
               actions=ACTIONS, width=WIDTH, quota=QUOTA,
               speed_weight=3, keep=32, maximum_expansions=MAXIMUM,
               bucket_addresses=list(bucket.values()))
    (out / "job.lua").write_text("return " + h.lua_value(job) + "\n")
    meta = dict(status="running", source=h.git_provenance(),
                hashes={key: digest(path) for key, path in dict(movie=R000, rom=rom,
                        runner=runner, driver=Path(__file__), worker=worker,
                        prior_plan=PREVIOUS / "plan.json", job=out / "job.lua").items()})
    try:
        with (out / "run.log").open("w") as log:
            subprocess.run([str(runner), str(worker)], cwd=ROOT,
                           env=dict(os.environ, SMB1_E104_JOB=str(out / "job.lua")),
                           stdout=log, stderr=subprocess.STDOUT, check=True, timeout=900)
        expansions, baseline, best = (out / "complete.txt").read_text().splitlines()
        assert int(expansions) <= MAXIMUM
        movies = prior["export_paths"](out, dict(branch=BRANCH), lines, indices, ACTIONS)
        meta.update(status="complete", expansions=int(expansions), baseline_x=float(baseline),
                    best_x=float(best), movie_sha256=movies,
                    csv_sha256={path.name: digest(path) for path in out.glob("*.csv")})
        print(f"{expansions} advances. Baseline X{baseline}, best X{best}.")
    except Exception as error:
        meta.update(status="failed", error=str(error))
        raise
    finally:
        (out / "run.json").write_text(json.dumps(meta, indent=2) + "\n")


if __name__ == "__main__":
    main()
