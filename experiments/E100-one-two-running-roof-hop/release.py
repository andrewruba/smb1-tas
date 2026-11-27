#!/usr/bin/env python3
"""Search Mario's controller release from the earlier Y32 support in 1-2."""

import argparse
from itertools import product
import json
import os
from pathlib import Path
import runpy
import subprocess

from support import OUT, ROOT, digest


HERE = Path(__file__).resolve().parent
BRANCH, LAST, END, WIDTH = 3578, 3607, 3662, 160
ACTIONS = sorted(sum(parts) for parts in product((0, 128), (0, 64), (0, 2), (0, 1)))
SEEDS = {
    "east": ("early-upper-entry.fm2", "14068dcf86491f376b58efd71a13e7cb7f014f9c7ec572cb3861c58c1226bea4"),
    "west": ("left-facing-entry.fm2", "07b5e365727e69e1ffd380cd1c07c2adf7905772e9da2066b2e8854707a9a398"),
}
RANKINGS = {"progress": 0, "close-camera": 2}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--seed", choices=SEEDS, required=True)
    parser.add_argument("--ranking", choices=RANKINGS, required=True)
    parser.add_argument("--attempt", type=int, default=1)
    args = parser.parse_args()
    name, expected = SEEDS[args.seed]
    movie = HERE / "candidates" / name
    assert digest(movie) == expected
    tools = runpy.run_path(str(ROOT / "experiments/E037-startup-input-beam/search.py"))
    harness = tools["h"]
    _, lines, indices, inputs = harness.read_movie(movie)
    assert all(row[0] == 0 and row[1] in ACTIONS for row in inputs[BRANCH:END])
    toolchain = json.loads((ROOT / "toolchain.json").read_text())
    rom = ROOT / toolchain["baseline"]["local_rom_path"]
    runner = ROOT / toolchain["nesl"]["executable_path"]
    assert digest(rom) == harness.ROM_SHA256 == toolchain["baseline"]["rom_file_sha256"]
    assert digest(runner) == "efb9b59a88e3069560c55b7dce8f0457346f0ea61de6cd2ee5ac5471f8196a71"
    worker = ROOT / "experiments/E099-one-two-wall-contact-search/search.lua"
    out = OUT / f"release-{args.seed}-{args.ranking}-{args.attempt:03d}"
    out.mkdir(parents=True)
    limit = (LAST - BRANCH) * WIDTH * len(ACTIONS)
    job = dict(rom=str(rom), out=str(out), inputs=inputs, branch=BRANCH, last=LAST,
               tail=END, width=WIDTH, actions=ACTIONS, expansion_limit=limit,
               target_height=32, target_separation=124, separation_weight=RANKINGS[args.ranking])
    job_path = out / "job.lua"
    job_path.write_text("return " + harness.lua_value(job) + "\n")
    source = harness.git_provenance()
    with (out / "runner.log").open("w") as stream:
        subprocess.run([str(runner), str(worker)], cwd=ROOT, stdout=stream, stderr=subprocess.STDOUT,
                       env=dict(os.environ, E099_INPUT_JOB=str(job_path)), timeout=450, check=True)
    expansions, controls = map(int, (out / "complete.txt").read_text().split())
    assert expansions <= limit and controls == END - BRANCH
    candidates = tools["export_paths"](out, {"branch": BRANCH}, lines, indices, ACTIONS)
    report = dict(status="complete", source=source, expansions=expansions, compared_frames=controls,
                  candidate_sha256=candidates, input_sha256={p.name: digest(p) for p in (movie, rom, worker, runner)},
                  outputs_sha256={p.name: digest(p) for p in out.glob("*.csv")})
    (out / "report.json").write_text(json.dumps(report, indent=2) + "\n")
    print(f"{args.seed}/{args.ranking}: {expansions} expansions and {len(candidates)} exported paths")


if __name__ == "__main__":
    main()
