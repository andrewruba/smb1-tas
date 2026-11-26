#!/usr/bin/env python3
"""Reconstruct the original-start direct-landing verification, without gameplay."""
import argparse
import csv
import hashlib
import json
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
NATIVE = ROOT / 'local/experiments/E042/height2-observed-001'
FCEUX = ROOT / 'local/experiments/E042/fceux-direct-001'


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def rows(path):
    with path.open(newline='') as stream:
        return list(csv.DictReader(stream))


def build():
    plan = json.loads((HERE / 'verification-direct-plan.json').read_text())
    assert (plan['first'], plan['last'], plan['new_input_trials']) == (6758, 6843, 0)
    trial = plan['native_trial']
    movie = ROOT / plan['movie']
    manifest = json.loads((HERE / 'height2/inputs.json').read_text())
    movie_hash = next(r['sha256'] for r in manifest['movies'] if r['trial_id'] == trial)
    assert movie_hash == plan['movie_sha256'] == sha(movie)
    validation = json.loads((FCEUX / 'validation.json').read_text())
    assert validation['status'] == 'complete' and validation['original_start']
    assert (validation['first'], validation['last'], validation['new_input_trials']) == (6758, 6843, 0)
    assert validation['hashes']['movie'] == movie_hash
    assert validation['settings'] == {'PAL': 0, 'NewPPU': 0}
    toolchain = json.loads((ROOT / 'toolchain.json').read_text())
    dependencies = dict(driver=HERE / 'verify_direct.py', worker=HERE / 'verify.lua',
        game_source=ROOT / 'external/smb1-disassembly/src/prg.asm',
        game_listing=ROOT / 'local/reference/smb1-disassembly/smb1.lst',
        harness=ROOT / 'scripts/try_inputs.py', toolchain=ROOT / 'toolchain.json',
        emulator=Path(toolchain['fceux']['binary_path']),
        rom=ROOT / toolchain['baseline']['local_rom_path'])
    for key, path in dependencies.items():
        assert validation['hashes'][key] == sha(path), key
    assert validation['hashes']['emulator'] == toolchain['fceux']['binary_sha256']
    assert validation['hashes']['rom'] == toolchain['baseline']['rom_file_sha256']
    assert (FCEUX / 'complete.txt').read_text() == 'ok\n'
    for name, digest in validation['outputs'].items():
        assert sha(FCEUX / name) == digest
    observation = json.loads((NATIVE / 'observation.json').read_text())
    assert observation['status'] == 'complete' and observation['job_reconstructed']
    assert observation['new_input_trials'] == 0
    for name, digest in observation['outputs_sha256'].items():
        assert sha(NATIVE / name) == digest
    observer = ROOT / 'experiments/E026-collision-discovery/observe.lua'
    assert sha(observer) == observation['worker_sha256']
    watches = {name: int(address, 16) for name, address in
               re.findall(r"\{'([^']+)',(0x[0-9a-f]+)\}", observer.read_text())}
    assert len(watches) == 51
    native = {int(r['frame']): r for r in rows(NATIVE / 'checkpoints.csv') if r['trial_id'] == trial}
    trace = {int(r['frame']): bytes.fromhex(r['ram_hex']) for r in rows(FCEUX / 'trace.csv')}
    assert set(native) == set(range(6759, 6844)) and set(trace) == set(range(6758, 6844))
    assert all(len(memory) == 2048 for memory in trace.values())
    assert trace[6758] == bytes.fromhex((NATIVE / 'branch-ram.hex').read_text().strip())
    terminal = next(r for r in rows(NATIVE / 'terminal.csv') if r['trial_id'] == trial)
    assert trace[6843] == bytes.fromhex(terminal['ram_hex'])
    for frame, row in native.items():
        for name, address in watches.items():
            assert int(row[name]) == trace[frame][address], (frame, name)
    hooks = rows(FCEUX / 'hooks.csv')
    selected = []
    for frame, site in ((6780, 'head_probe_result'), (6790, 'land')):
        matches = [r for r in hooks if int(r['frame']) == frame and r['site'] == site]
        assert len(matches) == 1
        row = matches[0]
        memory = bytes.fromhex(row['ram_hex'])
        selected.append(dict(frame=frame, site=site, cpu_a=int(row['cpu_a']),
            x=memory[0x6d]*256+memory[0x86]+memory[0x400]/256,
            y=memory[0xce], yspeed=memory[0x9f], speed=memory[0x57],
            metatile=memory[3], ram_sha256=hashlib.sha256(memory).hexdigest()))
    assert (selected[0]['cpu_a'], selected[0]['x'], selected[0]['y'], selected[0]['yspeed']) == (0, 456, 140, 252)
    assert (selected[1]['cpu_a'], selected[1]['x'], selected[1]['y'], selected[1]['speed']) == (82, 474.6875, 116, 34)
    assert (trace[6790][0xce], trace[6790][0x1d], trace[6790][0x57]) == (112, 0, 34)
    assert all(trace[f][0x57] > 0 for f in range(6773, 6791))
    end = trace[6843]
    x = end[0x6d]*256+end[0x86]+end[0x400]/256
    camera = end[0x71a]*256+end[0x71c]
    assert (x, camera, end[0x57], end[0xce], end[0x1d]) == (569.0625, 457, 40, 112, 0)
    paths = [HERE / 'verification-direct-plan.json', FCEUX / 'validation.json',
        FCEUX / 'trace.csv', FCEUX / 'hooks.csv', NATIVE / 'observation.json',
        NATIVE / 'checkpoints.csv', NATIVE / 'terminal.csv', NATIVE / 'branch-ram.hex']
    return dict(experiment='E042', status='verified_direct_top_landing', movie_sha256=movie_hash,
        original_start=True, new_input_trials=0, compared_updates=85, fields_per_update=51,
        matching_values=4335, matching_full_ram_snapshots=2, bytes_per_snapshot=2048,
        mismatches=0, hook_evidence=selected, grounded_frame=6790,
        endpoint=dict(frame=6843, x=x, camera=camera, separation=x-camera, speed=40, y=112, state=0,
                      x_gain_vs_e017=x-558.9375, separation_gain_vs_e017=x-camera-132.9375),
        fceux_provenance=validation,
        evidence_sha256={str(path.relative_to(ROOT)): sha(path) for path in paths},
        scope='Original-start FCEUX confirms an empty overhead probe and direct top landing with speed34 retained. The inherited continuation reaches6843 faster in X but with less camera separation. No correct warp, earlier section or full-run saving is established.')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--write', action='store_true')
    args = parser.parse_args()
    output = (json.dumps(build(), indent=2) + '\n').encode()
    path = HERE / 'evidence/verification-direct.json'
    if args.write:
        path.write_bytes(output)
    else:
        assert path.read_bytes() == output
    print('E042 direct landing:4335 watched values and both full RAM snapshots match original-start FCEUX; no timing gain.')
