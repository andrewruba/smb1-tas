#!/usr/bin/env python3
"""Read-only E015 double-stomp gravity and stomp observations of a completed harness job."""
import argparse
import hashlib
import json
import os
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--run', type=Path, required=True)
    parser.add_argument('--out', type=Path, required=True)
    parser.add_argument('--timeout', type=int, default=240)
    args = parser.parse_args()
    run, out = args.run.resolve(), args.out.resolve()
    meta = json.loads((run / 'run.json').read_text())
    assert meta['status'] == 'complete'
    runner = ROOT / 'external/nesl/build/nesl'
    worker = Path(__file__).with_suffix('.lua')
    assert sha(runner) == meta['hashes_sha256']['runner']
    out.mkdir(parents=True, exist_ok=False)
    with (out / 'runner.log').open('w') as log:
        subprocess.run(
            [str(runner), str(worker)],
            env=dict(os.environ, SMB1_HARNESS_JOB=str(run / 'job.lua'),
                     SMB1_BILL_OUT=str(out)),
            stdout=log, stderr=subprocess.STDOUT, check=True, timeout=args.timeout)
    assert (out / 'complete.txt').read_text() == 'ok\n'
    observation = dict(
        status='complete', source_run=str(run),
        source_run_sha256=sha(run / 'run.json'), job_sha256=sha(run / 'job.lua'),
        driver_sha256=sha(Path(__file__)), worker_sha256=sha(worker),
        runner_sha256=sha(runner),
        outputs_sha256={file.name: sha(file) for file in out.glob('*.csv')},
        note=('Read-only controller-driven replay of the unchanged source run; baseline RAM, gravity/stomp summary and checkpoint restoration passed. Low fall gravity is sampled from RAM; no RAM writes or values forced. Pit failure must be assessed using y_high and engine, not death_frame alone.'))
    (out / 'observation.json').write_text(json.dumps(observation, indent=2) + '\n')
    print('Observed', len(meta['config']['trials']), 'trials:', out)
