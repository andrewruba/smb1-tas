#!/usr/bin/env python3
"""Check and summarize the completed four fixed histories; never run gameplay."""
import argparse
import csv
import hashlib
import io
import json
import re
import shutil
from pathlib import Path
import check_definition
import generate

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
RUN = ROOT/'local/experiments/E043/running-pipe-001'
OBS = ROOT/'local/experiments/E043/running-pipe-observed-001'


def sha(path): return hashlib.sha256(path.read_bytes()).hexdigest()
def rows(path): return list(csv.DictReader(path.open()))
def encode(value): return (json.dumps(value, indent=2)+'\n').encode()


def state(frame, ram):
    b = bytes.fromhex(ram)
    x = b[0x6d]*256+b[0x86]+b[0x400]/256
    camera = b[0x71a]*256+b[0x71c]
    return dict(frame=frame, x=x, camera=camera, separation=x-camera,
                speed=b[0x57] if b[0x57]<128 else b[0x57]-256,
                cache=b[0x700], force=b[0x705], y=b[0xce], state=b[0x1d], engine=b[0xe],
                facing=b[0x33], moving=b[0x45], collision=b[0x490], side_timer=b[0x785],
                plant3_x=b[0x71]*256+b[0x8a], plant3_y=b[0xd2], plant3_collision=b[0x494],
                ram_sha256=hashlib.sha256(b).hexdigest())


def build():
    check_definition.check()
    manifest = json.loads((RUN/'run.json').read_text())
    report = json.loads((OBS/'observation.json').read_text())
    config = json.loads((HERE/'config.json').read_text())
    inputs = json.loads((HERE/'inputs.json').read_text())
    assert manifest['status'] == report['status'] == 'complete'
    assert manifest['config'] == config and manifest['source']['commit'].startswith('d50c5c6')
    assert sha(RUN/'run.json') == report['source_run_sha256']
    for name, expected in report['outputs_sha256'].items(): assert sha(OBS/name) == expected, name
    h = generate.harness()
    raw, lines, indices, original_inputs = h.read_movie(ROOT/generate.PARENT)
    job = h.validate_config(config, original_inputs)
    job.update(rom=manifest['rom'], out=str(RUN), inputs=original_inputs)
    assert (RUN/'job.lua').read_text() == 'return '+h.lua_value(job)+'\n'
    for key, path in [('movie',ROOT/generate.PARENT), ('config',HERE/'config.json'),
                      ('driver',ROOT/'scripts/try_inputs.py'), ('worker',ROOT/'scripts/try_inputs.lua'),
                      ('runner',ROOT/'external/nesl/build/nesl'), ('rom',Path(manifest['rom']))]:
        assert sha(path) == manifest['hashes_sha256'][key], key
    ids = ['baseline']+[t['id'] for t in config['trials']]
    geometry = {(r['trial_id'],int(r['frame'])):r['ram_hex'] for r in rows(OBS/'geometry-ram.csv')}
    assert set(geometry) == {(name,f) for name in ids for f in range(4798,4901)}
    old = {int(r['frame']):r['ram_hex'] for r in rows(ROOT/'local/experiments/E043/r000-001/ram.csv')}
    assert (OBS/'branch-ram.hex').read_text().strip() == old[4797]
    for f in range(4798,4901): assert geometry['baseline',f] == geometry['noop',f] == old[f]
    old_hashes = {int(r['frame']):r['ram_sha256'] for r in rows(HERE/'evidence/r000-ram-hashes.csv')}
    assert old_hashes == {f:hashlib.sha256(bytes.fromhex(old[f])).hexdigest() for f in range(4797,4901)}
    watches = [(name,int(address,16)) for name,address in re.findall(r"\{'([^']+)',(0x[0-9a-f]+)\}", (HERE/'observe.lua').read_text())]
    assert len(watches) == 51
    points = rows(OBS/'checkpoints.csv')
    assert len(points) == 515
    for row in points:
        b = bytes.fromhex(geometry[row['trial_id'],int(row['frame'])])
        assert all(int(row[name]) == b[address] for name,address in watches)
    first = {r['trial_id']:r['ram_hex'] for r in rows(RUN/'observations.csv')}
    second = {r['trial_id']:r['ram_hex'] for r in rows(OBS/'terminal.csv')}
    assert first == second and set(first) == set(ids)
    for name in ids: assert first[name] == geometry[name,4900]
    movies = []
    for trial, expected in zip(config['trials'],inputs['movies']):
        path = RUN/'candidates'/f"{trial['id']}.fm2"
        assert path.read_bytes() == h.edited_movie(lines,indices,trial)
        assert sha(path) == expected['sha256']
        movies.append(dict(trial_id=trial['id'],sha256=sha(path)))
    outcomes = []
    selected_rows = []
    for name in ids[1:]:
        states = [state(f,geometry[name,f]) for f in range(4798,4901)]
        contact = next((s for s in states if s['side_timer']==16),None)
        ground = next((s for s in states if contact and s['frame']>=contact['frame'] and s['state']==0 and s['y']==128),None)
        failure = next((s for s in states if s['engine']!=8),None)
        maxima = max((s for s in states if s['engine']==8),key=lambda s:s['separation'])
        outcomes.append(dict(trial_id=name,first_timer16=contact,first_lower_ground=ground,
                             first_nonplayable=failure,maximum_playable_separation=maxima,terminal=states[-1]))
        frames = {4824,4825,4831,4841,4860,4900}
        if contact: frames.add(contact['frame'])
        if ground: frames.add(ground['frame'])
        if failure: frames.update([failure['frame']-1,failure['frame']])
        for f in sorted(frames):
            s = state(f,geometry[name,f]); base = state(f,geometry['baseline',f])
            selected_rows.append(dict(trial_id=name,**s,baseline_x=base['x'],baseline_camera=base['camera'],
                baseline_speed=base['speed'],delta_x=s['x']-base['x'],delta_separation=s['separation']-base['separation']))
    summary = dict(id='E043',arm='running-pipe',status='local_contact_with_failed_exit',
        explicit_entries=4,unique_histories=4,new_observer_histories=0,source=manifest['source'],
        branch_frame=4797,end_frame=4900,definition_commit='d50c5c6',
        verification=dict(historical_branch_ram_pairs=1,historical_frame_ram_pairs=103,full_noop_ram_pairs=103,
                          terminal_ram_pairs=5,full_snapshots=515,watched_values_checked=515*51,
                          original_start_fceux_changed_replays=0),
        selected=dict(path=str((HERE/'candidates/jump-4808.fm2').relative_to(ROOT)),sha256=movies[2]['sha256'],
                      reason='Exact running contact and lower landing survive through4857; fixed recovery dies to plant at4858.'),
        provenance={str(p.relative_to(ROOT)):sha(p) for p in [RUN/'run.json',RUN/'job.lua',RUN/'results.csv',
            RUN/'observations.csv',OBS/'observation.json',OBS/'checkpoints.csv',OBS/'geometry-ram.csv',OBS/'terminal.csv']},
        movie_hashes=movies,outcomes=outcomes,
        scope='Four fixed native histories only. A surviving local contact is not a route gain. After-death coordinates are diagnostic only. No additional input trial, suffix repair, full-run claim or donor/native equivalence.')
    stream = io.StringIO()
    writer = csv.DictWriter(stream,fieldnames=list(selected_rows[0]),lineterminator='\n')
    writer.writeheader();writer.writerows(selected_rows)
    return {'evidence/results.json':encode(summary),'evidence/paired-states.csv':stream.getvalue().encode()}


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--write',action='store_true')
    args = parser.parse_args()
    artifacts = build()
    selected = HERE/'candidates/jump-4808.fm2'
    original = RUN/'candidates/jump-4808.fm2'
    if args.write:
        selected.parent.mkdir(exist_ok=True)
        shutil.copyfile(original,selected)
        for name,raw in artifacts.items(): (HERE/name).write_bytes(raw)
    else:
        for name,raw in artifacts.items(): assert (HERE/name).read_bytes()==raw,name
    assert selected.read_bytes()==original.read_bytes()
    print('E043 running-pipe catalog: four exact movies,515 full snapshots,26265 watched values and all controls pass.')
