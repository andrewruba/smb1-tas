#!/usr/bin/env python3
"""Bounded original-controller search around the 4-2 warp roof corner."""
import argparse
from hashlib import file_digest
from itertools import product
import json
import os
from pathlib import Path
import runpy
import subprocess


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
OUT = ROOT / "local/experiments/E107"
PREVIOUS = ROOT / "experiments/E037-startup-input-beam"
MOVIE = ROOT / "experiments/E017-acceleration-physics/camera/candidates/coast-nine-frame-retimed.fm2"
MOVIE_SHA = "d813704d3a11cb7390bf602802cd8e031aa4c0f646188796a4c1d7f54eb1215d"
BRANCH, END, WIDTH, QUOTA = 7612, 7666, 288, 24
ACTIONS = sorted(sum(mask) for mask in product((0, 128), (0, 64), (0, 32), (0, 2), (0, 1)))
CEILING = (END - BRANCH) * WIDTH * len(ACTIONS)


def digest(path):
    with path.open("rb") as stream:
        return file_digest(stream, "sha256").hexdigest()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    prior = runpy.run_path(str(PREVIOUS / "search.py"))
    h = prior["h"]
    assert digest(MOVIE) == MOVIE_SHA
    _, lines, indices, inputs = h.read_movie(MOVIE)
    assert all(not row[0] and row[1] in ACTIONS for row in inputs[BRANCH:END])
    runtime = json.loads((ROOT / "toolchain.json").read_text())
    rom = ROOT / runtime["baseline"]["local_rom_path"]
    runner = ROOT / runtime["nesl"]["executable_path"]
    worker = HERE / "search.lua"
    assert digest(rom) == h.ROM_SHA256 == runtime["baseline"]["rom_file_sha256"]
    assert digest(runner) == "efb9b59a88e3069560c55b7dce8f0457346f0ea61de6cd2ee5ac5471f8196a71"
    assert CEILING == 497664
    old_plan = json.loads((PREVIOUS / "plan.json").read_text())
    bucket = {key: address for key, address in old_plan["bucket_fields"].items() if key != "saved_pad"}
    if args.check:
        print(f"{len(ACTIONS)} masks, width {WIDTH}, ceiling {CEILING} native branches")
        return

    out = OUT / "beam-001"
    out.mkdir(parents=True, exist_ok=False)
    job = dict(rom=str(rom), out=str(out), inputs=inputs, branch=BRANCH, last=END,
               actions=ACTIONS, width=WIDTH, quota=QUOTA, maximum_expansions=CEILING,
               bucket_addresses=list(bucket.values()))
    job_path = out / "job.lua"
    job_path.write_text("return " + h.lua_value(job) + "\n")
    meta = dict(status="running", source=h.git_provenance(),
                hashes={key: digest(path) for key, path in dict(movie=MOVIE, rom=rom,
                        runner=runner, driver=Path(__file__), worker=worker,
                        prior_plan=PREVIOUS / "plan.json", job=job_path).items()})
    try:
        with (out / "run.log").open("w") as log:
            subprocess.run([str(runner), str(worker)], cwd=ROOT,
                           env=dict(os.environ, SMB1_E107_JOB=str(job_path)),
                           stdout=log, stderr=subprocess.STDOUT, check=True, timeout=900)
        expansions, compared = map(int, (out / "complete.txt").read_text().splitlines())
        assert expansions <= CEILING and compared == END - BRANCH
        movies = prior["export_paths"](out, dict(branch=BRANCH), lines, indices, ACTIONS)
        meta.update(status="complete", expansions=expansions, compared_frames=compared,
                    movie_sha256=movies, csv_sha256={p.name: digest(p) for p in out.glob("*.csv")})
        print(f"{expansions} native branches, {len(movies)} exported observations")
    except Exception as error:
        meta.update(status="failed", error=str(error))
        raise
    finally:
        (out / "run.json").write_text(json.dumps(meta, indent=2) + "\n")


if __name__ == "__main__":
    main()
