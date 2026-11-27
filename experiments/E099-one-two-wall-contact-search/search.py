#!/usr/bin/env python3
"""Replay original Super Mario Bros. controller movies around the first 1-2 wall contact."""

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
OUT = ROOT / "local/experiments/E099"
BRANCH, LAST, TAIL, WIDTH = 3569, 3602, 3662, 160
ACTIONS = sorted(sum(parts) for parts in product((0, 128), (0, 64), (0, 2), (0, 1)))
E075 = ROOT / "local/experiments/E075"
SEEDS = {
    "high-fall": (E075 / "rebound-001/candidates/one-3544-22-3577-3.fm2",
                  "f70f027a828bfd0162fecd3af903e0be7158135d7666cfcd3b2d51812249b7b6"),
    "near-apex": (E075 / "rebound-001/candidates/one-3548-20-3577-3.fm2",
                  "35a9d67161eca51de9e3254118075ad91a2fe57beb5bd31a121db7bf10ebd5e0"),
    "stock-height": (E075 / "rebound-001/candidates/one-3549-20-3582-5.fm2",
                     "72eccc44aa76972c7a0a2abb82d2065ee44e262aa2101b7a31c1cdb1694b036b"),
    "early-foot": (E075 / "seam-001/candidates/seam-3548-15-3563-3-3582.fm2",
                   "584e2b73ed5354f9a43ffbeb0cc03f24e74fd02a8fed281bdd598ace76940acc"),
    "r000": (ROOT / "movies/reference/happylee-smb-warps-1715M.fm2",
             "66f28af696f95f642ae962829d51a4d7071ee3255cf39b277c84c6f3ff6e191b"),
    "new-upper": (OUT / "lift2-001/candidates/j3559h7-b3563-p3572r3584.fm2",
                  "23f546c7effc1550968eaab5d93a360dc9e117ce3f7a40b2897f69a92433955c"),
    "archived-upper": (E075 / "rebound-001/candidates/one-3551-21-3577-3.fm2",
                       "2bebeea01e22ea2b7f13fb973e2ef7297ef5e4d55f75d37bff1bff4ea1e9b134"),
}
BRANCHES = {"new-upper": 3572, "archived-upper": 3575}


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--seed", choices=SEEDS, required=True)
    parser.add_argument("--attempt", type=int, default=1)
    args = parser.parse_args()
    movie, expected = SEEDS[args.seed]
    branch = BRANCHES.get(args.seed, BRANCH)
    assert digest(movie) == expected
    tools = runpy.run_path(str(ROOT / "experiments/E037-startup-input-beam/search.py"))
    harness = tools["h"]
    _, lines, indices, inputs = harness.read_movie(movie)
    assert all(row[0] == 0 and row[1] in ACTIONS for row in inputs[branch:TAIL])
    toolchain = json.loads((ROOT / "toolchain.json").read_text())
    rom = ROOT / toolchain["baseline"]["local_rom_path"]
    runner = ROOT / toolchain["nesl"]["executable_path"]
    assert digest(rom) == harness.ROM_SHA256 == toolchain["baseline"]["rom_file_sha256"]
    assert digest(runner) == "efb9b59a88e3069560c55b7dce8f0457346f0ea61de6cd2ee5ac5471f8196a71"

    out = OUT / f"{args.seed}-{args.attempt:03d}"
    out.mkdir(parents=True)
    worker = HERE / "search.lua"
    maximum = (LAST - branch) * WIDTH * len(ACTIONS)
    job = dict(rom=str(rom), out=str(out), inputs=inputs, branch=branch, last=LAST,
               tail=TAIL, width=WIDTH, actions=ACTIONS, expansion_limit=maximum)
    job_path = out / "job.lua"
    job_path.write_text("return " + harness.lua_value(job) + "\n")
    source = harness.git_provenance()
    with (out / "runner.log").open("w") as stream:
        subprocess.run([str(runner), str(worker)], cwd=ROOT, stdout=stream, stderr=subprocess.STDOUT,
                       env=dict(os.environ, E099_INPUT_JOB=str(job_path)), timeout=450, check=True)
    expansions, controls = map(int, (out / "complete.txt").read_text().split())
    assert expansions <= maximum and controls == TAIL - branch
    candidates = tools["export_paths"](out, {"branch": branch}, lines, indices, ACTIONS)
    report = dict(status="complete", source=source, expansions=expansions, compared_frames=controls,
                  hashes={file.name: digest(file) for file in (movie, rom, runner, worker, job_path)},
                  candidates=candidates, outputs_sha256={file.name: digest(file) for file in out.glob("*.csv")})
    (out / "report.json").write_text(json.dumps(report, indent=2) + "\n")
    print(f"{args.seed}: {expansions} controller expansions, {controls} control updates, {len(candidates)} selected paths")


if __name__ == "__main__":
    main()
