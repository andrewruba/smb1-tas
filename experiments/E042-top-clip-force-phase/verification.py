#!/usr/bin/env python3
"""Reconstruct independent E042 evidence from unchanged original-start replays."""
import argparse
import csv
import hashlib
import json
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
NATIVE = ROOT / 'local/experiments/E042/pilot-observed-001'


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def rows(path):
    with path.open(newline='') as stream:
        return list(csv.DictReader(stream))


def build():
    plan = json.loads((HERE / 'verification-plan.json').read_text())
    assert plan['new_input_trials'] == 0
    report = json.loads((NATIVE / 'observation.json').read_text())
    assert report['status'] == 'complete' and report['job_reconstructed']
    assert report['new_input_trials'] == 0
    for name, digest in report['outputs_sha256'].items():
        assert sha(NATIVE / name) == digest, name
    worker = ROOT / 'experiments/E026-collision-discovery/observe.lua'
    assert sha(worker) == report['worker_sha256']
    watches = {name: int(address, 16) for name, address in
               re.findall(r"\{'([^']+)',(0x[0-9a-f]+)\}", worker.read_text())}
    assert len(watches) == 51
    native = {(r['trial_id'], int(r['frame'])): r for r in rows(NATIVE / 'checkpoints.csv')}
    branch = bytes.fromhex((NATIVE / 'branch-ram.hex').read_text().strip())
    toolchain = json.loads((ROOT / 'toolchain.json').read_text())
    movies = {r['trial_id']: r['sha256'] for r in json.loads((HERE / 'inputs.json').read_text())['movies']}
    details = []
    for item in plan['replays']:
        movie = ROOT / item['movie']
        name = movie.stem
        first, last = item['first'], item['last']
        out = ROOT / f'local/experiments/E042/fceux-{name}-001'
        validation = json.loads((out / 'validation.json').read_text())
        assert validation['status'] == 'complete' and validation['original_start']
        assert (validation['first'], validation['last']) == (first, last)
        assert validation['new_input_trials'] == 0
        assert validation['settings'] == {'PAL': 0, 'NewPPU': 0}
        assert validation['hashes']['movie'] == item['sha256'] == movies[name] == sha(movie)
        dependencies = dict(driver=HERE / 'verify.py', worker=HERE / 'verify.lua',
            game_source=ROOT / 'external/smb1-disassembly/src/prg.asm',
            game_listing=ROOT / 'local/reference/smb1-disassembly/smb1.lst',
            harness=ROOT / 'scripts/try_inputs.py', toolchain=ROOT / 'toolchain.json',
            emulator=Path(toolchain['fceux']['binary_path']),
            rom=ROOT / toolchain['baseline']['local_rom_path'])
        for key, path in dependencies.items():
            assert validation['hashes'][key] == sha(path), key
        assert validation['hashes']['emulator'] == toolchain['fceux']['binary_sha256']
        assert validation['hashes']['rom'] == toolchain['baseline']['rom_file_sha256']
        assert (out / 'complete.txt').read_text() == 'ok\n'
        for filename, digest in validation['outputs'].items():
            assert sha(out / filename) == digest, filename
        trace = {int(r['frame']): bytes.fromhex(r['ram_hex']) for r in rows(out / 'trace.csv')}
        assert set(trace) == set(range(first, last + 1))
        assert all(len(memory) == 2048 for memory in trace.values())
        assert trace[first] == branch
        for frame in range(first + 1, last + 1):
            for field, address in watches.items():
                assert trace[frame][address] == int(native[name, frame][field]), (name, frame, field)
        hooks = rows(out / 'hooks.csv')
        def selected(frame, site):
            matches = [r for r in hooks if int(r['frame']) == frame and r['site'] == site]
            assert len(matches) == 1, (name, frame, site, len(matches))
            row = matches[0]
            memory = bytes.fromhex(row['ram_hex'])
            return dict(frame=frame, site=site, cpu_a=int(row['cpu_a']),
                x=memory[0x6d]*256+memory[0x86]+memory[0x400]/256,
                y=memory[0xce], speed=memory[0x57], force=memory[0x705],
                cached_speed=memory[0x700], friction_high=memory[0x701],
                friction_low=memory[0x702], facing=memory[0x33], moving=memory[0x45],
                ram_sha256=hashlib.sha256(memory).hexdigest())
        if name == 'k6':
            friction = selected(6773, 'friction')
            assert (friction['speed'], friction['force'], friction['friction_high'], friction['friction_low']) == (40, 216, 0, 208)
            assert (trace[6773][0x57], trace[6773][0x705], trace[6774][0x57]) == (40, 8, 40)
            # Earlier calls only mask a collision direction; require the actual
            # blocking result, rather than equating entry to a speed reset.
            first_block = min(frame for frame in range(first + 1, last + 1)
                              if trace[frame][0x785] == 16 and trace[frame][0x57] == 0)
            assert first_block == 6787
            evidence = [friction, selected(6773, 'horizontal_return'), selected(6787, 'impede')]
        else:
            assert name == 'k2'
            end = trace[6843]
            assert end[0x6d]*256+end[0x86]+end[0x400]/256 == 559.25
            assert end[0x71a]*256+end[0x71c] == 427
            assert (end[0x57], end[0xce], end[0x1d]) == (40, 112, 0)
            evidence = [selected(6790, 'impede'), selected(6791, 'impede'), selected(6817, 'friction')]
        paths = [out / 'validation.json', out / 'trace.csv', out / 'hooks.csv']
        details.append(dict(trial_id=name, first=first, last=last, matching_updates=last-first,
            matching_values=(last-first)*51, matching_full_branch_ram_bytes=2048,
            hooks=evidence, provenance=validation,
            evidence_sha256={str(path.relative_to(ROOT)): sha(path) for path in paths}))
    paths = [HERE / 'verification-plan.json', NATIVE / 'observation.json',
             NATIVE / 'checkpoints.csv', NATIVE / 'branch-ram.hex']
    return dict(experiment='E042', status='verified_local_mechanisms', original_start=True,
        new_input_trials=0, total_matching_values=sum(r['matching_values'] for r in details),
        full_branch_ram_comparisons=2, mismatches=0, replays=details,
        evidence_sha256={str(path.relative_to(ROOT)): sha(path) for path in paths},
        scope='k6 retains speed40 through the turn but hits the wall early; k2 retains a fractional X lead through the top clip with camera one pixel farther forward. These unchanged diagnostic replays do not establish a successful later route or a time saving.')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--write', action='store_true')
    args = parser.parse_args()
    result = build()
    output = (json.dumps(result, indent=2) + '\n').encode()
    path = HERE / 'evidence/verification.json'
    if args.write:
        path.write_bytes(output)
    else:
        assert path.read_bytes() == output
    print(f"E042 FCEUX: {result['total_matching_values']} watched values and two full branch RAM snapshots match; local mechanisms only.")
