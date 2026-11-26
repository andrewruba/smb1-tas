#!/usr/bin/env python3
"""Check original-start FCEUX evidence for the unchanged fast pipe approach."""
import argparse
import json
import re
from pathlib import Path
from verification_hop import sha, rows, state

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
OUT = ROOT/'local/experiments/E042/fceux-upper-001'


def build():
    plan = json.loads((HERE/'verification-upper-plan.json').read_text())
    assert (plan['first'], plan['last'], plan['new_input_trials']) == (6889, 7056, 0)
    for path, digest in plan['files_sha256'].items():
        assert sha(ROOT/path) == digest, path
    validation = json.loads((OUT/'validation.json').read_text())
    assert validation['status'] == 'complete' and validation['original_start']
    assert (validation['first'], validation['last'], validation['new_input_trials']) == (6889, 7056, 0)
    assert validation['hashes']['movie'] == plan['movie_sha256'] == sha(ROOT/plan['movie'])
    assert validation['settings'] == dict(PAL=0, NewPPU=0)
    chain = json.loads((ROOT/'toolchain.json').read_text())
    dependencies = dict(driver=HERE/'verify_upper.py', worker=HERE/'verify.lua',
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
    assert set(trace) == set(range(6889, 7057)) and all(len(b) == 2048 for b in trace.values())
    watches = {name: int(address, 16) for name, address in re.findall(
        r"\{'([^']+)',(0x[0-9a-f]+)\}",
        (ROOT/'experiments/E026-collision-discovery/observe.lua').read_text())}
    assert len(watches) == 51
    native = {int(r['frame']): r for r in rows(directory/'checkpoints.csv')
              if r['trial_id'] == plan['trial'] and 6890 <= int(r['frame']) <= 7056}
    assert set(native) == set(range(6890, 7057))
    for frame, row in native.items():
        for name, address in watches.items():
            assert int(row[name]) == trace[frame][address], (frame, name)
    assert trace[6889] == bytes.fromhex((directory/'branch-ram.hex').read_text().strip())
    full = {int(r['frame']): bytes.fromhex(r['ram_hex']) for r in rows(directory/'geometry-ram.csv')
            if r['trial_id'] == plan['trial']}
    assert set(full) == set(range(6890, 6961))
    assert all(trace[frame] == memory for frame, memory in full.items())
    states = [state(f, trace[f]) for f in (6921, 6940, 7045, 7055, 7056)]
    assert (states[0]['x'], states[0]['y'], states[0]['state'], states[0]['speed']) == (801.8125, 112, 0, 40)
    assert (states[1]['x'], states[1]['camera'], states[1]['speed']) == (849.3125, 737, 40)
    assert (states[2]['x'], states[2]['y'], states[2]['speed'], states[2]['state']) == (1111.8125, 176, 40, 0)
    assert (trace[7045][0x700], trace[7045][0x705], trace[7045][0x6fc]) == (40, 128, 193)
    assert (states[-1]['x'], states[-1]['y'], states[-1]['speed'], states[-1]['side_timer']) == (1138.3125, 176, 0, 16)
    assert all(trace[f][0x57] == 40 for f in range(6890, 7056))
    hooks = [r for r in rows(OUT/'hooks.csv') if r['frame'] == '7056' and r['site'] == 'impede']
    assert len(hooks) == 1
    memory = bytes.fromhex(hooks[0]['ram_hex'])
    assert (memory[0x6d]*256+memory[0x86]+memory[0x400]/256, memory[0xce], memory[0x57]) == (1139.3125, 176, 40)
    evidence = [HERE/'verification-upper-plan.json', HERE/'verification_hop.py',
                OUT/'validation.json', OUT/'trace.csv', OUT/'hooks.csv']
    return dict(experiment='E042', status='verified_fast_pipe_approach', new_input_trials=0,
        original_start=True, movie=plan['movie'], movie_sha256=plan['movie_sha256'],
        compared_updates=167, fields_per_update=51, matching_values=8517,
        matching_full_ram_snapshots=72, bytes_per_snapshot=2048, mismatches=0,
        checkpoints=states, pipe_hook=dict(frame=7056, pre_x=1139.3125, post_x=1138.3125, y=176),
        fceux_provenance=validation, evidence_sha256={str(p.relative_to(ROOT)): sha(p) for p in evidence},
        scope='Original-start FCEUX confirms the upper crossing and preserved47.875px local lead to the later pipe. A held button prevents a timely fresh jump; the inherited route hits the pipe. No earlier correct section or full-run saving is established.')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--write', action='store_true')
    args = parser.parse_args()
    raw = (json.dumps(build(), indent=2)+'\n').encode()
    path = HERE/'evidence/verification-upper.json'
    if args.write:
        assert not path.exists()
        path.write_bytes(raw)
    else:
        assert path.read_bytes() == raw
    print('E042 fast pipe approach:8517 watched values and72 full RAM snapshots match original-start FCEUX; no timing gain.')
