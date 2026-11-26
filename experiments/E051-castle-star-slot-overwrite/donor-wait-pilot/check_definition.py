#!/usr/bin/env python3
"""Offline E051 fixed-history validation; never starts an emulator."""
import csv
import hashlib
import json
from pathlib import Path

from generate import HERE, ROOT, SOURCE, WAITS, movie_bytes, sha


def check():
    definition = json.loads((HERE / 'definition.json').read_text())
    for name, digest in definition['files_sha256'].items():
        assert sha(ROOT / name) == digest, name
    plan = json.loads((HERE / 'plan.json').read_text())
    assert plan['id'] == 'E051' and plan['arm'] == 'donor-wait-pilot'
    assert plan['bounds'] == dict(waits=[0, 384, 512, 640], insert_after=7469,
        frames_each=9400, replays=4, completed_frames_total=37600,
        trace_windows=[[1, 32], [7300, 9400]], snapshots_each=2133,
        snapshots_total=8532, changed_input_histories=3,
        prefix_comparison_snapshots_each=202, baseline_comparison_snapshots=2133,
        historical_full_ram_pairs_total=2739, timeout_seconds=180,
        extra_yields_each=8, bootstrap_after_callbacks_each=2)
    assert plan['source']['path'] == str(SOURCE.relative_to(ROOT))
    assert sha(SOURCE) == plan['source']['sha256']
    source = SOURCE.read_bytes()
    source_rows = [r for r in source.splitlines(keepends=True) if r.startswith(b'|')]
    header = source[:source.index(b'|')]
    assert b'port0 1\n' in header and b'port1 0\n' in header and b'port2 0\n' in header
    assert b'palFlag 0\n' in header and b'NewPPU 0\n' in header
    assert [x['wait'] for x in plan['movies']] == list(WAITS)
    for item in plan['movies']:
        wait = item['wait']; data = movie_bytes(wait)
        assert hashlib.sha256(data).hexdigest() == item['sha256']
        assert data[:data.index(b'|')] == header
        rows = [r for r in data.splitlines(keepends=True) if r.startswith(b'|')]
        assert len(rows) == item['input_rows'] == 24429 + wait
        assert rows[:7469] == source_rows[:7469]
        assert rows[7469:7469 + wait] == [b'|0|........|||\n'] * wait
        assert rows[7469 + wait:] == source_rows[7469:]
        if not wait:
            assert data == source
    tc = json.loads((ROOT / 'toolchain.json').read_text())
    runtime = plan['runtime']
    assert runtime['binary'] == tc['fceux']['binary_path']
    assert sha(runtime['binary']) == runtime['binary_sha256'] == tc['fceux']['binary_sha256']
    assert sha(ROOT / runtime['rom']) == runtime['rom_sha256'] == tc['baseline']['rom_file_sha256']
    assert runtime['settings'] == {'SDL.PAL': 0, 'SDL.NewPPU': 0}
    reference = ROOT / plan['reference']['trace']
    assert sha(reference) == plan['reference']['sha256']
    needed = set(range(1, 33)) | set(range(7300, 9401))
    seen = set()
    with reference.open() as stream:
        for row in csv.DictReader(stream):
            frame = int(row['frame'])
            if frame in needed:
                assert frame not in seen
                assert len(bytes.fromhex(row['ram_hex'])) == 2048
                seen.add(frame)
    assert seen == needed
    worker = (HERE / 'observe.lua').read_text()
    for forbidden in ('joypad.', 'memory.write', 'memory.setregister', 'registerexec',
                      'savestate.', 'emu.poweron', 'emu.softreset'):
        assert forbidden not in worker, forbidden
    return plan, len(definition['files_sha256'])


if __name__ == '__main__':
    plan, pins = check()
    print(f'E051 donor wait: {pins} pins; four exact whole movies; 2133 archived full-RAM frames; no emulator started.')
