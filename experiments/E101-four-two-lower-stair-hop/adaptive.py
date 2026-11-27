#!/usr/bin/env python3
"""Try consecutive controller changes around Mario's measured 4-2 wall contacts."""

import argparse
from itertools import product
import json
import os
from pathlib import Path
import runpy
import subprocess

from hop import END, LOWER, LOWER_SHA256
from scout import OUT, ROOT, digest


HERE = Path(__file__).resolve().parent
SEEDS = {
    "early": (7535, LOWER, LOWER_SHA256),
    "cached": (7562, HERE / "candidates/cached-contact.fm2",
               "828f930b599bccd8dd0c60cec41314124fbd50d31cc5dfc8e63103fe023b35b1"),
}
WIDTH = 144
ACTIONS = sorted(sum(parts) for parts in product((0, 128), (0, 64), (0, 2), (0, 1)))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("seed", choices=SEEDS)
    parser.add_argument("--attempt", type=int, default=1)
    args = parser.parse_args()
    seed = args.seed
    branch, movie, expected = SEEDS[seed]
    assert digest(movie) == expected
    tools = runpy.run_path(str(ROOT / "experiments/E037-startup-input-beam/search.py"))
    harness = tools["h"]
    _, lines, indices, inputs = harness.read_movie(movie)
    assert all(row[0] == 0 and row[1] in ACTIONS for row in inputs[branch:END])
    toolchain = json.loads((ROOT / "toolchain.json").read_text())
    rom = ROOT / toolchain["baseline"]["local_rom_path"]
    runner = ROOT / toolchain["nesl"]["executable_path"]
    assert digest(rom) == harness.ROM_SHA256 == toolchain["baseline"]["rom_file_sha256"]
    assert digest(runner) == "efb9b59a88e3069560c55b7dce8f0457346f0ea61de6cd2ee5ac5471f8196a71"
    worker = ROOT / "experiments/E099-one-two-wall-contact-search/search.lua"
    out = OUT / f"adaptive-{seed}-{args.attempt:03d}"
    out.mkdir(parents=True)
    limit = (END - branch) * WIDTH * len(ACTIONS)
    job = dict(rom=str(rom), out=str(out), inputs=inputs, branch=branch, last=END,
               tail=END, width=WIDTH, actions=ACTIONS, expansion_limit=limit, target_chamber=1)
    job_path = out / "job.lua"
    job_path.write_text("return " + harness.lua_value(job) + "\n")
    source = harness.git_provenance()
    with (out / "runner.log").open("w") as stream:
        subprocess.run([str(runner), str(worker)], cwd=ROOT, stdout=stream, stderr=subprocess.STDOUT,
                       env=dict(os.environ, E099_INPUT_JOB=str(job_path)), timeout=450, check=True)
    expansions, controls = map(int, (out / "complete.txt").read_text().split())
    assert expansions <= limit and controls == END - branch
    candidates = tools["export_paths"](out, {"branch": branch}, lines, indices, ACTIONS)
    summary = dict(status="complete", source=source, expansions=expansions, compared_frames=controls,
                   candidates=candidates, input_sha256={p.name: digest(p) for p in (movie, rom, worker, runner)},
                   output_sha256={p.name: digest(p) for p in out.glob("*.csv")})
    (out / "report.json").write_text(json.dumps(summary, indent=2) + "\n")
    print(f"{seed}: {expansions} controller expansions and {len(candidates)} exported paths")


if __name__ == "__main__":
    main()
