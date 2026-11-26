#!/usr/bin/env python3
"""Observe completed E030 trial inputs without changing gameplay or horizons."""
import argparse
import hashlib
import json
import os
import subprocess
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--run", type=Path, required=True)
    p.add_argument("--out", type=Path, required=True)
    a = p.parse_args()
    run, out = a.run.resolve(), a.out.resolve()
    m = json.loads((run / "run.json").read_text())
    assert m["status"] == "complete"
    assert out.parent == ROOT / "local/experiments/E030"
    runner = ROOT / "external/nesl/build/nesl"
    worker = HERE / "observe.lua"
    assert sha(runner) == m["hashes_sha256"]["runner"]
    out.mkdir(parents=True, exist_ok=False)
    with (out / "runner.log").open("w") as stream:
        subprocess.run([str(runner), str(worker)], env=dict(os.environ,
            SMB1_HARNESS_JOB=str(run / "job.lua"), E030_COLLISION_OUT=str(out)),
            stdout=stream, stderr=subprocess.STDOUT, check=True, timeout=180)
    assert (out / "complete.txt").read_text() == "ok\n"
    report = dict(status="complete", source_run=str(run), source_run_sha256=sha(run / "run.json"),
        job_sha256=sha(run / "job.lua"), driver_sha256=sha(Path(__file__)), worker_sha256=sha(worker),
        runner_sha256=sha(runner), branch_frame=m["config"]["branch_frame"],
        end_frame=m["config"]["end_frame"], explicit_reobservations=len(m["config"]["trials"]),
        new_input_trials=0, automatic_controls=2,
        outputs_sha256={f.name: sha(f) for f in out.glob("*.csv")}, branch_ram_sha256=sha(out / "branch-ram.hex"),
        note="Exact completed inputs and original horizons; no game-memory writes; full savestate restoration plus baseline trace/RAM repeat.")
    (out / "observation.json").write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps({k: report[k] for k in ("status", "explicit_reobservations", "new_input_trials")}))


if __name__ == "__main__":
    main()
