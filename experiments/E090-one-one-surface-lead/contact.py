#!/usr/bin/env python3
"""Reuse E080's button-by-button search from the new measured 1-1 approaches."""
import argparse
import csv
from hashlib import sha256
from itertools import product
import json
import os
import subprocess
import sys

from scout import OUT, PARENT, ROOT


sys.path.insert(0, str(ROOT / "scripts"))
from try_inputs import ROM_SHA256, git_provenance, lua_value, read_movie  # noqa: E402


WORKER = ROOT / "experiments/E080-one-one-stair-descent/contact.lua"
WORKER_SHA = "8afb0deb2d75673c1103f9e3df34b46c1f82ff6617225e7569276a3aa00161f6"
SURFACES = ("shift", "combined", "combined-force")
COMMON, BRANCH, LAST, WIDTH = 1065, 1278, 1293, 256
ACTIONS = [horizontal + buttons for horizontal in (0, 64, 128, 192) for buttons in range(4)]


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def prepare(surface, parent):
    directory = OUT / "stair-001"
    report = json.loads((directory / "run.json").read_text())
    assert report["status"] == "complete" and digest(PARENT) == report["hashes_sha256"]["movie"]
    trace = directory / "trace.csv"
    assert digest(trace) == report["outputs_sha256"]["trace.csv"]
    with trace.open() as stream:
        states = {row["episode_id"]: row["ram_hex"] for row in csv.DictReader(stream)
                  if int(row["frame"]) == BRANCH and row["episode_id"].startswith(surface + "-j")}
    seeds, provenance = [], {}
    for (jump, hold), phase in product(((0, 0), (1232, 1), (1233, 1)), (0, 6)):
        seed = f"{surface}-j{jump}h{hold}-r{phase}"
        path = directory / "candidates" / f"{seed}.fm2"
        assert digest(path) == report["candidate_sha256"][path.name]
        _, _, _, movie = read_movie(path)
        assert movie[:COMMON] == parent[:COMMON] and movie[LAST:] == parent[LAST:]
        assert all((a[0], a[2]) == (b[0], b[2]) for a, b in zip(movie, parent, strict=True))
        snapshot = bytes.fromhex(states[seed])
        assert len(snapshot) == 2048 and snapshot[0x0e] == 8
        seeds.append(dict(id=seed, branch_ram_hex=states[seed],
                          masks={frame: movie[frame - 1][1] for frame in range(COMMON + 1, LAST + 1)}))
        provenance[seed] = dict(movie_sha256=digest(path), ram_sha256=sha256(snapshot).hexdigest())
    assert len(seeds) == len({seed["branch_ram_hex"] for seed in seeds}) == 6
    return seeds, provenance


def run(surface):
    assert digest(WORKER) == WORKER_SHA
    runtime = json.loads((ROOT / "toolchain.json").read_text())
    rom = ROOT / runtime["baseline"]["local_rom_path"]
    runner = ROOT / runtime["nesl"]["executable_path"]
    assert digest(rom) == ROM_SHA256
    assert digest(runner) == "efb9b59a88e3069560c55b7dce8f0457346f0ea61de6cd2ee5ac5471f8196a71"
    _, _, _, inputs = read_movie(PARENT)
    seeds, seed_pins = prepare(surface, inputs)
    output = OUT / f"contact-{surface}-001"
    output.mkdir(parents=True, exist_ok=False)
    job = dict(common=COMMON, branch=BRANCH, last=LAST, width=WIDTH, actions=ACTIONS,
               max_expansions=len(seeds) * (LAST - BRANCH) * WIDTH * len(ACTIONS),
               rom=str(rom), out=str(output), inputs=inputs[:LAST], seeds=seeds)
    path = output / "job.lua"
    path.write_text("return " + lua_value(job) + "\n")
    source = git_provenance()
    assert not source["dirty"]
    with (output / "runner.log").open("w") as log:
        subprocess.run([str(runner), str(WORKER)], cwd=ROOT,
                       env=dict(os.environ, SMB1_E080_CONTACT_JOB=str(path)),
                       stdout=log, stderr=subprocess.STDOUT, check=True, timeout=480)
    counters = dict(line.split("=", 1) for line in (output / "complete.txt").read_text().splitlines())
    assert counters.pop("status") == "ok"
    counters = {key: int(value) for key, value in counters.items()}
    assert counters["expanded"] <= job["max_expansions"] and counters["controls"] == len(seeds)
    evidence = dict(status="complete", source=source, counters=counters, seeds=seed_pins,
                    worker_sha256=digest(WORKER), job_sha256=digest(path),
                    files_sha256={path.name: digest(path) for path in output.glob("*.csv")})
    (output / "run.json").write_text(json.dumps(evidence, indent=2) + "\n")
    print(counters)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("surface", choices=SURFACES)
    run(parser.parse_args().surface)
