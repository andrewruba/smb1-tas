#!/usr/bin/env python3
"""Check the frozen E048 definition without starting an emulator."""
import hashlib
import json
import re
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def check():
    definition = json.loads((HERE/'definition.json').read_text())
    for name, digest in definition['files_sha256'].items():
        assert sha(ROOT/name) == digest, name
    plan = json.loads((HERE/'plan.json').read_text())
    assert plan['id'] == 'E048'
    assert plan['end_frame'] == 8050 and plan['trace_window'] == [7932, 8050]
    assert plan['bounds'] == dict(replays=3, frame_advances=24150,
                                  after_frame_ram_snapshots=357,
                                  new_input_histories=0)
    assert [m['id'] for m in plan['movies']] == ['r000', 'failed-splice', 'verified-suffix']
    movies = []
    for item in plan['movies']:
        path = ROOT/item['path']
        assert sha(path) == item['sha256']
        rows = [line for line in path.read_bytes().splitlines() if line.startswith(b'|')]
        assert len(rows) == 17868
        assert rows[0].split(b'|')[1] == b'1', 'Preserve original reset'
        assert all(row.split(b'|')[1] == b'0' for row in rows[1:])
        movies.append(rows)
    assert movies[0][7932:] == movies[1][7932:] == movies[2][7932:], 'Complete common suffix'
    tc = json.loads((ROOT/'toolchain.json').read_text())
    assert plan['runtime']['binary'] == tc['fceux']['binary_path']
    assert sha(Path(plan['runtime']['binary'])) == plan['runtime']['binary_sha256'] == tc['fceux']['binary_sha256']
    rom = (ROOT/plan['runtime']['rom']).read_bytes()
    assert hashlib.sha256(rom).hexdigest() == plan['runtime']['rom_sha256']
    listing = (ROOT/'local/reference/smb1-disassembly/smb1.lst').read_text()
    worker = (HERE/'observe.lua').read_text()
    for hook in plan['hooks']:
        address = int(hook['address'], 16)
        code = bytes.fromhex(hook['opcode'])
        assert rom[16+address-0x8000:16+address-0x8000+len(code)] == code
        assert re.search(r'^0'+f'{address:04X}'+r'\s+'+re.escape(' '.join(f'{v:02X}' for v in code)), listing, re.M), hook['site']
        assert f"{{0x{address:04x},'{hook['site']}',{hook['window'][0]},{hook['window'][1]}}}" in worker
    assert 'memory.write' not in worker and 'memory.setregister' not in worker
    return plan, len(definition['files_sha256'])


if __name__ == '__main__':
    _, count = check()
    print(f'E048: {count} pins, three unchanged movies, common suffix and seven hook opcodes pass; no emulator started.')
