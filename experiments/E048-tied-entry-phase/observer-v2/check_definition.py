#!/usr/bin/env python3
"""Offline validation of E048 observer v2; never launches gameplay."""
import hashlib
import json
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def check():
    definition = json.loads((HERE/'definition.json').read_text())
    for name, digest in definition['files_sha256'].items():
        assert sha(ROOT/name) == digest, name
    plan = json.loads((HERE/'plan.json').read_text())
    assert plan['id'] == 'E048' and plan['version'] == 2
    assert plan['bounds'] == dict(calibration_frames=32, observation_replays=3,
        observation_frames_each=8050, total_actual_completed_frames=24182,
        full_ram_snapshots=485, new_input_histories=0, extra_yields_per_run=8,
        bootstrap_after_callbacks_per_run=2, hook_events_per_run=2048)
    assert [m['id'] for m in plan['movies']] == ['r000', 'failed-splice', 'verified-suffix']
    movies = []
    for item in plan['movies']:
        p = ROOT/item['path']; assert sha(p) == item['sha256']
        movie = [r for r in p.read_bytes().splitlines() if r.startswith(b'|')]
        assert len(movie) == 17868 and movie[0].split(b'|')[1] == b'1'
        assert all(r.split(b'|')[1] == b'0' for r in movie[1:])
        assert sha(ROOT/item['reference_trace']) == item['reference_trace_sha256']
        movies.append(movie)
    assert movies[0][:32] == movies[1][:32] == movies[2][:32]
    assert movies[0][7932:] == movies[1][7932:] == movies[2][7932:]
    tc = json.loads((ROOT/'toolchain.json').read_text())
    assert plan['runtime']['binary'] == tc['fceux']['binary_path']
    assert sha(Path(plan['runtime']['binary'])) == tc['fceux']['binary_sha256'] == plan['runtime']['binary_sha256']
    rom = (ROOT/plan['runtime']['rom']).read_bytes()
    assert hashlib.sha256(rom).hexdigest() == plan['runtime']['rom_sha256']
    listing = (ROOT/'local/reference/smb1-disassembly/smb1.lst').read_text()
    worker = (HERE/'observe.lua').read_text()
    for hook in plan['hooks']:
        address = int(hook['address'],16); code = bytes.fromhex(hook['opcode'])
        assert rom[16+address-0x8000:16+address-0x8000+len(code)] == code
        assert re.search(r'^0'+f'{address:04X}'+r'\s+'+re.escape(' '.join(f'{v:02X}' for v in code)), listing, re.M)
        assert f"{{0x{address:04x},'{hook['site']}'}}" in worker
    assert 'memory.write' not in worker and 'memory.setregister' not in worker
    return plan, len(definition['files_sha256'])


if __name__ == '__main__':
    _, count = check()
    print(f'E048 v2: {count} pins, unchanged movies and seven hook sites pass; no emulator started.')
