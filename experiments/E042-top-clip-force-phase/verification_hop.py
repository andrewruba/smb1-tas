#!/usr/bin/env python3
"""Check original-start FCEUX evidence for the unchanged fast recovery/hop."""
import argparse
import csv
import hashlib
import json
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
OUT = ROOT / 'local/experiments/E042/fceux-hop-001'


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def rows(path):
    with path.open(newline='') as stream:
        return list(csv.DictReader(stream))


def state(frame, memory):
    x = memory[0x6d] * 256 + memory[0x86] + memory[0x400] / 256
    camera = memory[0x71a] * 256 + memory[0x71c]
    return dict(frame=frame, x=x, camera=camera, separation=x-camera,
                y=memory[0xce], speed=memory[0x57], state=memory[0x1d],
                side_timer=memory[0x785], facing=memory[0x33],
                ram_sha256=hashlib.sha256(memory).hexdigest())


def build():
    plan = json.loads((HERE / 'verification-hop-plan.json').read_text())
    assert (plan['first'], plan['last'], plan['new_input_trials']) == (6758, 6916, 0)
    for path, digest in plan['files_sha256'].items():
        assert sha(ROOT/path) == digest, path
    validation = json.loads((OUT / 'validation.json').read_text())
    assert validation['status'] == 'complete' and validation['original_start']
    assert (validation['first'], validation['last'], validation['new_input_trials']) == (6758, 6916, 0)
    assert validation['hashes']['movie'] == plan['movie_sha256'] == sha(ROOT/plan['movie'])
    assert validation['settings'] == dict(PAL=0, NewPPU=0)
    chain = json.loads((ROOT/'toolchain.json').read_text())
    dependencies = dict(driver=HERE/'verify_hop.py', worker=HERE/'verify.lua',
        game_source=ROOT/'external/smb1-disassembly/src/prg.asm',
        game_listing=ROOT/'local/reference/smb1-disassembly/smb1.lst',
        harness=ROOT/'scripts/try_inputs.py', toolchain=ROOT/'toolchain.json',
        emulator=Path(chain['fceux']['binary_path']), rom=ROOT/chain['baseline']['local_rom_path'])
    for key, path in dependencies.items():
        assert validation['hashes'][key] == sha(path), key
    assert validation['hashes']['emulator'] == chain['fceux']['binary_sha256']
    assert validation['hashes']['rom'] == chain['baseline']['rom_file_sha256']
    assert (OUT/'complete.txt').read_text() == 'ok\n'
    for name, digest in validation['outputs'].items():
        assert sha(OUT/name) == digest, name
    trace = {int(r['frame']): bytes.fromhex(r['ram_hex']) for r in rows(OUT/'trace.csv')}
    assert set(trace) == set(range(6758, 6917))
    assert all(len(memory) == 2048 for memory in trace.values())
    watches = {name: int(address, 16) for name, address in re.findall(
        r"\{'([^']+)',(0x[0-9a-f]+)\}",
        (ROOT/'experiments/E026-collision-discovery/observe.lua').read_text())}
    assert len(watches) == 51
    compared = 0
    for source in plan['sources']:
        directory = ROOT/source['path']
        report = json.loads((directory/'observation.json').read_text())
        assert report['status'] == 'complete' and report['job_reconstructed']
        assert report['new_input_trials'] == 0
        for name, digest in report['outputs_sha256'].items():
            assert sha(directory/name) == digest, name
        native = {int(r['frame']): r for r in rows(directory/'checkpoints.csv')
                  if r['trial_id'] == source['trial'] and source['first'] <= int(r['frame']) <= source['last']}
        assert set(native) == set(range(source['first'], source['last']+1))
        for frame, row in native.items():
            for name, address in watches.items():
                assert int(row[name]) == trace[frame][address], (frame, name)
                compared += 1
        assert trace[source['first']-1] == bytes.fromhex((directory/'branch-ram.hex').read_text().strip())
    assert compared == 8058
    hop = ROOT/plan['sources'][-1]['path']
    full = {int(r['frame']): bytes.fromhex(r['ram_hex']) for r in rows(hop/'geometry-ram.csv')
            if r['trial_id'] == 'j6853-h3'}
    assert set(full) == set(range(6844, 6917))
    assert all(trace[frame] == memory for frame, memory in full.items())
    states = [state(frame, trace[frame]) for frame in (6843, 6873, 6889, 6907, 6916)]
    assert (states[0]['x'], states[0]['camera'], states[0]['speed'], states[0]['y']) == (606.8125, 494, 40, 112)
    assert (states[2]['x'], states[2]['camera'], states[2]['speed'], states[2]['y'], states[2]['state']) == (721.8125, 609, 40, 112, 0)
    assert all(trace[f][0x1d] == 0 for f in range(6889, 6907))
    assert trace[6907][0x1d] == 2
    before, after = trace[6872], trace[6873]
    assert before[0x17] == after[0x17] == 6
    assert (before[0x1f], after[0x1f], before[0x492], after[0x492]) == (0, 4, 0, 1)
    assert (before[0x484], after[0x484], before[0x9f], after[0x9f]) == (0, 1, 4, 252)
    assert not after[0x6fc] & 0x80
    assert (states[-1]['x'], states[-1]['y'], states[-1]['speed'], states[-1]['side_timer']) == (788.3125, 131, 0, 16)
    evidence = [HERE/'verification-hop-plan.json', OUT/'validation.json', OUT/'trace.csv', OUT/'hooks.csv']
    return dict(experiment='E042', status='verified_fast_recovery_and_early_hop', new_input_trials=0,
        original_start=True, movie=plan['movie'], movie_sha256=plan['movie_sha256'],
        compared_updates=158, fields_per_update=51, matching_values=compared,
        matching_full_ram_snapshots=76, bytes_per_snapshot=2048, mismatches=0,
        checkpoints=states, first_ground=6889, enemy_stomps=[dict(frame=6873, slot=1)],
        fceux_provenance=validation, evidence_sha256={str(p.relative_to(ROOT)): sha(p) for p in evidence},
        scope='Original-start FCEUX confirms the fast recovery, one middle-Goomba stomp and ground eleven frames earlier without X loss. The inherited gap continuation still blocks. No correct earlier section or full-run saving is established.')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--write', action='store_true')
    args = parser.parse_args()
    raw = (json.dumps(build(), indent=2)+'\n').encode()
    path = HERE/'evidence/verification-hop.json'
    if args.write:
        assert not path.exists()
        path.write_bytes(raw)
    else:
        assert path.read_bytes() == raw
    print('E042 fast hop:8058 watched values and76 full RAM snapshots match original-start FCEUX; no timing gain.')
