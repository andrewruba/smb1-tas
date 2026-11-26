#!/usr/bin/env python3
"""Check original-start FCEUX evidence for the unchanged repeating pipe correction."""
import argparse
import json
import re
from pathlib import Path
from verification_hop import sha, rows, state

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
OUT = ROOT/'local/experiments/E042/fceux-pipe-correction-001'


def build():
    plan = json.loads((HERE/'verification-pipe-plan.json').read_text())
    assert (plan['first'], plan['last'], plan['new_input_trials']) == (7044, 7110, 0)
    for path, digest in plan['files_sha256'].items():
        assert sha(ROOT/path) == digest, path
    validation = json.loads((OUT/'validation.json').read_text())
    assert validation['status'] == 'complete' and validation['original_start']
    assert (validation['first'], validation['last'], validation['new_input_trials']) == (7044, 7110, 0)
    assert validation['hashes']['movie'] == plan['movie_sha256'] == sha(ROOT/plan['movie'])
    assert validation['settings'] == dict(PAL=0, NewPPU=0)
    chain = json.loads((ROOT/'toolchain.json').read_text())
    dependencies = dict(driver=HERE/'verify_pipe.py', worker=HERE/'verify.lua',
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
    directory = ROOT/plan['native']
    report = json.loads((directory/'observation.json').read_text())
    assert report['status'] == 'complete' and report['job_reconstructed'] and report['new_input_trials'] == 0
    for name, digest in report['outputs_sha256'].items():
        assert sha(directory/name) == digest, name
    trace = {int(r['frame']): bytes.fromhex(r['ram_hex']) for r in rows(OUT/'trace.csv')}
    assert set(trace) == set(range(7044, 7111)) and all(len(b) == 2048 for b in trace.values())
    watches = {name: int(address, 16) for name, address in re.findall(
        r"\{'([^']+)',(0x[0-9a-f]+)\}",
        (ROOT/'experiments/E026-collision-discovery/observe.lua').read_text())}
    assert len(watches) == 51
    native = {int(r['frame']): r for r in rows(directory/'checkpoints.csv')
              if r['trial_id'] == plan['trial'] and 7045 <= int(r['frame']) <= 7110}
    assert set(native) == set(range(7045, 7111))
    for frame, row in native.items():
        for name, address in watches.items():
            assert int(row[name]) == trace[frame][address], (frame, name)
    assert trace[7044] == bytes.fromhex((directory/'branch-ram.hex').read_text().strip())
    full = {int(r['frame']): bytes.fromhex(r['ram_hex']) for r in rows(directory/'geometry-ram.csv')
            if r['trial_id'] == plan['trial']}
    assert set(full) == set(range(7045, 7111))
    assert all(trace[frame] == memory for frame, memory in full.items())
    states = [state(f, trace[f]) for f in (7059, 7065, 7066, 7085, 7086, 7110)]
    assert (states[0]['x'], states[0]['y'], states[0]['speed'], states[0]['side_timer']) == (1145.375, 134, 0, 16)
    assert (states[1]['x'], states[1]['y'], states[1]['speed'], states[1]['state'], states[1]['camera']) == (1151.25, 144, 0, 0, 1034)
    assert (trace[7065][0x700], trace[7065][0x705], trace[7065][0x33], trace[7065][0x45]) == (0, 252, 2, 2)
    corrections = []
    for f in range(7066, 7086):
        s = state(f, trace[f])
        assert (s['x'], s['y'], s['speed'], s['state'], s['camera'], s['side_timer']) == (1151.25+f-7065, 144, 0, 0, 1034, 16)
        assert trace[f][0x6fc] == 64 and trace[f][0xe] == 8
        corrections.append(dict(frame=f, x=s['x'], camera=s['camera'], side_timer=s['side_timer']))
    assert (states[4]['x'], states[4]['y'], states[4]['state'], trace[7086][0x9f]) == (1172.25, 140, 1, 252)
    assert (states[-1]['x'], states[-1]['y'], states[-1]['speed'], states[-1]['separation']) == (1197.5, 162, 24, 150.5)
    assert all(trace[f][0xe] == 8 for f in trace)
    hooks = [r for r in rows(OUT/'hooks.csv') if r['frame'] == '7059' and r['site'] == 'impede']
    assert len(hooks) == 1
    memory = bytes.fromhex(hooks[0]['ram_hex'])
    assert (memory[0x6d]*256+memory[0x86]+memory[0x400]/256, memory[0xce], memory[0x57]) == (1146.375, 134, 40)
    evidence = [HERE/'verification-pipe-plan.json', HERE/'verification_hop.py',
                OUT/'validation.json', OUT/'trace.csv', OUT/'hooks.csv']
    return dict(experiment='E042', status='verified_repeating_pipe_correction', new_input_trials=0,
        original_start=True, movie=plan['movie'], movie_sha256=plan['movie_sha256'],
        compared_updates=66, fields_per_update=51, matching_values=3366,
        matching_full_ram_snapshots=67, bytes_per_snapshot=2048, mismatches=0,
        checkpoints=states, corrections=corrections, pipe_hook=dict(frame=7059, pre_x=1146.375, post_x=1145.375, y=134),
        fceux_provenance=validation, evidence_sha256={str(p.relative_to(ROOT)): sha(p) for p in evidence},
        scope='Original-start FCEUX confirms the interior landing, twenty repeated one-pixel corrections with fixed camera and a safe exit past the plant. At7110 the witness is28.875px behind E017 with raw24 versus40. This is a repeatable offset mechanism, not a verified timing gain.')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--write', action='store_true')
    args = parser.parse_args()
    raw = (json.dumps(build(), indent=2)+'\n').encode()
    path = HERE/'evidence/verification-pipe.json'
    if args.write:
        assert not path.exists()
        path.write_bytes(raw)
    else:
        assert path.read_bytes() == raw
    print('E042 repeating pipe correction:3366 watched values and67 full RAM snapshots match original-start FCEUX; no timing gain.')
