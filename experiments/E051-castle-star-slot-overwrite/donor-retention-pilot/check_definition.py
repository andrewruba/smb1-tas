#!/usr/bin/env python3
"""Check fixed E051 retention inputs and completed references without playback."""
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
    assert plan['id'] == 'E051' and plan['arm'] == 'donor-retention-pilot'
    assert plan['bounds'] == dict(waits=[512, 768], insert_after=7469,
        a_only_frames=[7688, 7711], frames_each=9800, replays=2,
        completed_frames_total=19600, trace_windows=[[1, 32], [7300, 9800]],
        snapshots_each=2533, snapshots_total=5066, changed_input_histories=2,
        prefix_comparison_end=7687, prefix_comparison_snapshots_each=420,
        historical_full_ram_pairs_total=840, timeout_seconds=180,
        extra_yields_each=8, bootstrap_after_callbacks_each=2)
    assert plan['source']['path'] == str(SOURCE.relative_to(ROOT))
    assert sha(SOURCE) == plan['source']['sha256']
    source = SOURCE.read_bytes()
    source_rows = [r for r in source.splitlines(keepends=True) if r.startswith(b'|')]
    header = source[:source.index(b'|')]
    assert len(source_rows) == 24429
    assert b'port1 0\n' in header and b'port2 0\n' in header
    assert [item['wait'] for item in plan['movies']] == list(WAITS)
    for item in plan['movies']:
        wait = item['wait']; data = movie_bytes(wait)
        assert hashlib.sha256(data).hexdigest() == item['sha256']
        assert data[:data.index(b'|')] == header
        rows = [r for r in data.splitlines(keepends=True) if r.startswith(b'|')]
        assert len(rows) == item['input_rows'] == 24429 + wait
        assert rows[:7469] == source_rows[:7469]
        assert rows[7469 + wait:] == source_rows[7469:]
        for frame in range(7470, 7470 + wait):
            expected = b'|0|.......A|||\n' if 7688 <= frame <= 7711 else b'|0|........|||\n'
            assert rows[frame - 1] == expected, frame
        assert all(r.split(b'|')[1] == b'0' and r.split(b'|')[3:] == [b'', b'', b'\n'] for r in rows)
        reference = plan['references'][str(wait)]
        expected_old_wait = 512 if wait == 512 else 640
        assert reference['old_wait'] == expected_old_wait
        run_path = ROOT / reference['run']; directory = run_path.parent
        run = json.loads(run_path.read_text()); start = json.loads((ROOT / reference['start']).read_text())
        assert run['status'] == 'complete' and run['actual_completed_frames_verified'] is True
        assert run['wait'] == start['wait'] == expected_old_wait
        assert run['actual_completed_frames'] == run['end_counter'] == 9400
        assert run['trace_rows'] == 2133 and run['historical_full_ram_pairs'] == 202
        assert run['exit_code'] == 0 and start['source']['dirty'] is False
        assert start['source']['commit'] == 'bd110e953efbad8ec7c659601f9e8266d068e5c1'
        assert run['start_sha256'] == sha(ROOT / reference['start'])
        for name, digest in run['outputs_sha256'].items():
            assert Path(name).name == name
            assert sha(directory / name) == digest, name
        old_rows = [r for r in (directory / 'movie.fm2').read_bytes().splitlines(keepends=True) if r.startswith(b'|')]
        assert rows[:7687] == old_rows[:7687]
        needed = set(range(1, 33)) | set(range(7300, 7688))
        seen = set()
        with (ROOT / reference['trace']).open() as stream:
            for row in csv.DictReader(stream):
                frame = int(row['frame'])
                if frame in needed:
                    assert frame not in seen and len(bytes.fromhex(row['ram_hex'])) == 2048
                    seen.add(frame)
        assert seen == needed and len(seen) == 420
    tc = json.loads((ROOT / 'toolchain.json').read_text())
    runtime = plan['runtime']
    assert runtime['binary'] == tc['fceux']['binary_path']
    assert sha(runtime['binary']) == runtime['binary_sha256'] == tc['fceux']['binary_sha256']
    assert sha(ROOT / runtime['rom']) == runtime['rom_sha256'] == tc['baseline']['rom_file_sha256']
    assert runtime['settings'] == {'SDL.PAL': 0, 'SDL.NewPPU': 0}
    worker = (HERE / 'observe.lua').read_text()
    old_worker = (HERE.parent / 'donor-wait-pilot/observe.lua').read_text()
    assert worker == old_worker.replace('9400', '9800').replace('2133', '2533')
    for forbidden in ('joypad.', 'memory.write', 'memory.setregister', 'registerexec',
                      'savestate.', 'emu.poweron', 'emu.softreset'):
        assert forbidden not in worker, forbidden
    return plan, len(definition['files_sha256'])


if __name__ == '__main__':
    _, pins = check()
    print(f'E051 donor retention: {pins} pins; two fixed movies; 840 completed-reference RAM pairs available; no emulator started.')
