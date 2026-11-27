#!/usr/bin/env python3
"""Check E056's fixed inputs, pinned runtime and historical control offline."""
import csv
import json
import hashlib
from generate import HERE, ROOT, SOURCE, movie_bytes, sha

def check():
    definition = json.loads((HERE/'definition.json').read_text())
    for name, digest in definition['files_sha256'].items():
        assert sha(ROOT/name) == digest, name
    plan = json.loads((HERE/'plan.json').read_text())
    assert plan['id'] == 'E056' and plan['arm'] == 'stair-pass'
    assert plan['bounds'] == dict(waits=[512], insert_after=7469,
        left_only_frames=[7670,7710], right_only_frames=[7711,7730], a_only_frames=[7776,7823], frames_each=7900, replays=1,
        completed_frames_total=7900, trace_windows=[[1,32],[7300,7900]],
        snapshots_each=633, snapshots_total=633, changed_input_histories=1,
        prefix_comparison_end=7775, prefix_comparison_snapshots_each=508,
        historical_full_ram_pairs_total=508, timeout_seconds=180,
        extra_yields_each=8, bootstrap_after_callbacks_each=2)
    assert sha(SOURCE) == plan['source']['sha256']
    source = SOURCE.read_bytes().splitlines(keepends=True)
    first = next(i for i,r in enumerate(source) if r.startswith(b'|'))
    assert len(source[first:]) == 24429
    data = movie_bytes(512)
    lines = data.splitlines(keepends=True)
    assert lines[:first] == source[:first]
    rows = lines[first:]
    assert len(rows) == 24941
    assert rows[:7469] == source[first:first+7469]
    assert rows[7981:] == source[first+7469:]
    for frame in range(7470,7982):
        expected = b'|0|.L......|||\n' if 7670 <= frame <= 7710 else (b'|0|R.......|||\n' if 7711 <= frame <= 7730 else (b'|0|.......A|||\n' if 7776 <= frame <= 7823 else b'|0|........|||\n'))
        assert rows[frame-1] == expected, frame
    assert all(r.split(b'|')[1] == b'0' and r.split(b'|')[3:] == [b'',b'',b'\n'] for r in rows)
    assert hashlib.sha256(data).hexdigest() == plan['movies'][0]['sha256']
    ref = plan['references']['512']
    run = json.loads((ROOT/ref['run']).read_text())
    start = json.loads((ROOT/ref['start']).read_text())
    assert run['status'] == 'complete' and run['actual_completed_frames_verified']
    assert run['actual_completed_frames'] == 7900 and run['wait'] == 512
    assert run['exit_code'] == 0 and run['start_sha256'] == sha(ROOT/ref['start'])
    assert start['source'] == dict(commit='0a1f32ffd2f07944d0d8eaeb5234b5fd0abc253d',dirty=False)
    directory = (ROOT/ref['run']).parent
    for name,digest in run['outputs_sha256'].items():
        assert sha(directory/name) == digest, name
    old = [r for r in (directory/'movie.fm2').read_bytes().splitlines(keepends=True) if r.startswith(b'|')]
    assert rows[:7775] == old[:7775]
    with (ROOT/ref['trace']).open() as stream:
        selected = [r for r in csv.DictReader(stream) if int(r['frame']) <= 7775]
    assert [int(r['frame']) for r in selected] == list(range(1,33))+list(range(7300,7776))
    assert all(len(bytes.fromhex(r['ram_hex'])) == 2048 for r in selected)
    tc = json.loads((ROOT/'toolchain.json').read_text())
    runtime = plan['runtime']
    assert runtime['binary'] == tc['fceux']['binary_path']
    assert sha(runtime['binary']) == runtime['binary_sha256'] == tc['fceux']['binary_sha256']
    assert sha(ROOT/runtime['rom']) == runtime['rom_sha256'] == tc['baseline']['rom_file_sha256']
    worker = (HERE/'observe.lua').read_text()
    old_worker = (ROOT/'experiments/E051-castle-star-slot-overwrite/donor-retention-pilot/observe.lua').read_text()
    assert worker == old_worker.replace('E051_DONOR_OUT','E056_DONOR_OUT').replace('9800','7900').replace('2533','633')
    for forbidden in ('joypad.','memory.write','memory.setregister','registerexec','savestate.','emu.poweron','emu.softreset'):
        assert forbidden not in worker
    return plan,len(definition['files_sha256'])

if __name__ == '__main__':
    _,pins=check()
    print(f'E056: {pins} pins; one fixed movie; 508 historical RAM pairs available; no emulator started.')
