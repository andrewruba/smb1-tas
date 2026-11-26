#!/usr/bin/env python3
"""Generate and validate exact finite E018 wall configs; never run an emulator."""
import argparse
import importlib.util
import json
from pathlib import Path
from common import ROOT, BASE, BASE_SHA, sha
from airborne import generate as airborne
from early_ground import generate as early_ground
HERE = Path(__file__).parent

def prepare(out):
    out.mkdir(exist_ok=False, parents=True)
    spec = importlib.util.spec_from_file_location('unchanged_harness', ROOT/'scripts/try_inputs.py')
    harness = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(harness)
    raw, lines, indices, inputs = harness.read_movie(BASE)
    configs = [('airborne-001', airborne())] + [(f'early-ground-{i+1:03}', early_ground(i)) for i in range(5)]
    reports = []
    for name, config in configs:
        harness.validate_config(config, inputs)
        path = out / (name + '.json')
        path.write_text(json.dumps(config, indent=2) + '\n')
        reports.append(dict(name=name, entries=len(config['trials']), branch=config['branch_frame'], horizon=config['end_frame'], config_sha256=sha(path)))
    air = configs[0][1]
    checks = [('air-h2-s16180-d16183-D', 'pipe-one-sixteenth-short.fm2'),
              ('air-h2-s16180-d16184-D', 'pipe-top-run-tie.fm2')]
    control_hashes = {}
    for trial_id, filename in checks:
        trial = next(t for t in air['trials'] if t['id'] == trial_id)
        generated = harness.edited_movie(lines, indices, trial)
        expected = ROOT/'experiments/E017-acceleration-physics/wall/candidates'/filename
        assert generated == expected.read_bytes(), trial_id
        control_hashes[trial_id] = sha(expected)
    report = dict(status='prepared_not_executed', parent='R000', parent_sha256=BASE_SHA,
                  total_defined_entries=sum(r['entries'] for r in reports),
                  airborne_entries=841, early_ground_entries=4101,
                  conditional_geometry_ceiling=290, arm_ceiling=5232,
                  shared_reserve_allocated=0, configs=reports,
                  positive_and_negative_control_hashes=control_hashes,
                  shared_harness_sha256={p.name:sha(p) for p in [ROOT/'scripts/try_inputs.py',ROOT/'scripts/try_inputs.lua']},
                  scripts_sha256={p.name:sha(p) for p in HERE.glob('*.py')},
                  observer_workers_sha256={p.name:sha(p) for p in HERE.glob('*.lua')})
    (HERE/'plan.json').write_text(json.dumps(report, indent=2)+'\n')
    print(json.dumps(report, indent=2))
if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--out', type=Path, required=True)
    prepare(p.parse_args().out)
