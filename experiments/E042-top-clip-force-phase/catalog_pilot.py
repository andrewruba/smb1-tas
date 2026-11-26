#!/usr/bin/env python3
"""Check/archive the completed E042 nine-entry pilot; never run gameplay."""
import argparse
import csv
import hashlib
import importlib.util
import io
import json
import re
import subprocess
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
RUN = ROOT/'local/experiments/E042/pilot-001'
OBS = ROOT/'local/experiments/E042/pilot-observed-001'
COMMIT = '623ffb12d1b24b365e08a32dd4dc7fdb8b536fab'


def digest(data): return hashlib.sha256(data).hexdigest()
def sha(path): return digest(path.read_bytes())
def read(path): return json.loads(path.read_text())
def rows(path): return list(csv.DictReader(path.open(newline='')))
def blob(value): return (json.dumps(value,indent=2)+'\n').encode()
def x(row): return row['xpage']*256+row['x']+row['xsub']/256
def camera(row): return row['camera_page']*256+row['camera_x']
def git_bytes(name):
    return subprocess.check_output(['git','-C',str(ROOT),'show',f'{COMMIT}:{name}'])


def module(name,path):
    spec = importlib.util.spec_from_file_location(name,path)
    result = importlib.util.module_from_spec(spec); spec.loader.exec_module(result)
    return result


def csv_blob(values):
    output = io.StringIO(newline='')
    writer = csv.DictWriter(output,fieldnames=list(values[0]),lineterminator='\n')
    writer.writeheader(); writer.writerows(values)
    return output.getvalue().encode()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--write',action='store_true'); args = parser.parse_args()
    prefix = str(HERE.relative_to(ROOT))+'/'
    definition = read(HERE/'definition.json'); pins = definition['files_sha256']
    assert len(pins)==23 and git_bytes(prefix+'definition.json')==(HERE/'definition.json').read_bytes()
    for name,expected in pins.items():
        data = (ROOT/name).read_bytes() if name.startswith(('external/','roms/')) else git_bytes(name)
        assert digest(data)==expected,name
        if name not in {prefix+p for p in ('README.md','experiment.json','results.csv')}:
            assert sha(ROOT/name)==expected,name
    for name,data in module('e042_generator',HERE/'generate.py').build().items():
        assert (HERE/name).read_bytes()==data,name
    harness = module('e042_catalog_harness',ROOT/'scripts/try_inputs.py')
    manifest,observation = read(RUN/'run.json'),read(OBS/'observation.json')
    plan,inputs = read(HERE/'plan.json'),read(HERE/'inputs.json')
    assert manifest['status']==observation['status']=='complete'
    assert manifest['source']==dict(commit=COMMIT,dirty=False)
    assert (RUN/'complete.txt').read_text()==(OBS/'complete.txt').read_text()=='ok\n'
    config = read(HERE/'config.json'); assert config==manifest['config']
    parent = ROOT/plan['parent_movie']
    paths = dict(movie=parent,config=HERE/'config.json',runner=ROOT/'external/nesl/build/nesl',
        rom=Path(manifest['rom']),driver=ROOT/'scripts/try_inputs.py',worker=ROOT/'scripts/try_inputs.lua')
    assert manifest['hashes_sha256']=={k:sha(p) for k,p in paths.items()}
    _,lines,indices,pads = harness.read_movie(parent)
    job = harness.validate_config(config,pads); job.update(rom=manifest['rom'],out=str(RUN),inputs=pads)
    assert (RUN/'job.lua').read_text()=='return '+harness.lua_value(job)+'\n'
    assert observation['source_run_sha256']==sha(RUN/'run.json')
    assert observation['job_reconstructed'] and observation['job_sha256']==sha(RUN/'job.lua')
    assert observation['driver_sha256']==sha(HERE/'observe.py')
    worker = ROOT/'experiments/E026-collision-discovery/observe.lua'
    assert observation['worker_sha256']==sha(worker) and observation['runner_sha256']==sha(paths['runner'])
    assert observation['branch_ram_sha256']==sha(OBS/'branch-ram.hex')
    for name,expected in observation['outputs_sha256'].items(): assert sha(OBS/name)==expected,name
    native = {r['trial_id']:bytes.fromhex(r['ram_hex']) for r in rows(RUN/'observations.csv')}
    replay = {r['trial_id']:bytes.fromhex(r['ram_hex']) for r in rows(OBS/'terminal.csv')}
    assert native==replay and len(native)==10 and native['baseline']==native['k0']
    traces = defaultdict(dict)
    for row in rows(OBS/'checkpoints.csv'):
        ident = row.pop('trial_id')
        traces[ident][int(row['frame'])]={k:int(v) for k,v in row.items()}
    assert set(traces)==set(native) and traces['baseline']==traces['k0']
    watches = {k:int(a,16) for k,a in re.findall(r"\{'(\w+)',(0x[0-9a-f]+)\}",worker.read_text())}
    assert len(watches)==51
    results = {r['trial_id']:r for r in rows(RUN/'results.csv')}
    predicate = dict(world=7,level=0,mode=1,task=3,engine=8,area_type=1,pointer=48,entrance=0)
    first_target = {}
    for ident,trace in traces.items():
        assert list(trace)==list(range(6759,8001)) and len(native[ident])==2048
        assert all(trace[8000][k]==native[ident][a] for k,a in watches.items())
        assert results[ident]['ram_sha256']==digest(native[ident])
        first = next((f for f,r in trace.items() if all(r[k]==v for k,v in predicate.items())),None)
        assert results[ident]['target_frame']==('' if first is None else str(first))
        first_target[ident]=first
    assert first_target['baseline']==first_target['k0']==7933
    for expected in rows(HERE/'evidence/prefix.csv'):
        frame = int(expected['frame'])
        if frame==6758: continue
        assert all(int(v)==traces['baseline'][frame][k] for k,v in expected.items())
    assert observation['historical_prefix_values']==592 and observation['historical_prefix_mismatches']==0
    assert observation['terminal_ram_pairs']==observation['target_frame_pairs']==10
    entries,checkpoints = [],[]
    movie_hashes = {r['trial_id']:r['sha256'] for r in inputs['movies']}
    selected = ('k1','k2','k6')
    sample_frames = (6759,6764,6768,6772,6773,6774,6784,6786,6787,6788,6789,6790,6791,
                     6799,6805,6814,6817,6843,6950,6951,6952,6960,7135,7163,7238,7356,7933,8000)
    baseline = traces['baseline']
    for trial in config['trials']:
        ident = trial['id']; trace = traces[ident]
        raw = harness.edited_movie(lines,indices,trial)
        assert (RUN/f'candidates/{ident}.fm2').read_bytes()==raw
        assert digest(raw)==movie_hashes[ident]==manifest['candidate_sha256'][ident+'.fm2']
        if ident in selected: assert (HERE/f'candidates/{ident}.fm2').read_bytes()==raw
        diffs = [(f,k) for f in range(6759,6773) for k in plan['movement_gate']['equal_to_inherited_fields']
                 if trace[f][k]!=baseline[f][k]]
        assert not diffs
        contact = next(f for f in range(6775,6800) if trace[f]['side_timer']==16)
        endpoint = trace[6843]
        entries.append(dict(trial_id=ident,movie_sha256=digest(raw),target_frame=first_target[ident],
            terminal8000_ram_sha256=digest(native[ident]),movement_gate_mismatches=len(diffs),
            speed6773=trace[6773]['speed'],force6773=trace[6773]['force'],speed6774=trace[6774]['speed'],
            first_side_reset=contact,position6843=x(endpoint),camera6843=camera(endpoint),
            separation6843=x(endpoint)-camera(endpoint),delta_x6843=x(endpoint)-x(baseline[6843]),
            delta_separation6843=(x(endpoint)-camera(endpoint))-(x(baseline[6843])-camera(baseline[6843])),
            **endpoint))
        checkpoints += [dict(trial_id=ident,**trace[f]) for f in sample_frames]
    assert [r['trial_id'] for r in entries if r['speed6773']==r['speed6774']==40]==['k6','k7']
    for ident in ('k1','k2'):
        assert baseline[6951]['state']==0 and traces[ident][6951]['state']==2
        assert traces[ident][6952]['state']==2 and traces[ident][6960]['side_timer']==16
    source_paths = [RUN/name for name in ('run.json','job.lua','results.csv','observations.csv','complete.txt')]
    source_paths += [OBS/name for name in ('observation.json','checkpoints.csv','terminal.csv','summary.csv','branch-ram.hex','complete.txt')]
    summary = dict(status='pilot_complete_positive_prefix',source_commit=COMMIT,source_dirty=False,
        definition_sha256=sha(HERE/'definition.json'),definition_pins=23,explicit_entries=9,changed_entries=8,
        harness_automatic_controls=2,unchanged_reobservations=9,observer_automatic_controls=2,
        movement_gate=dict(frames_each=14,fields_each=30,histories=9,comparisons=3780,mismatches=0),
        integer_speed_gate=['k6','k7'],historical_prefix_values=592,historical_prefix_mismatches=0,
        full_terminal_ram_pairs=10,terminal_bytes_each=2048,target_frame_pairs=10,first_target_frames=first_target,
        selected=[dict(trial_id=i,path=f'candidates/{i}.fm2',sha256=movie_hashes[i]) for i in selected],
        source_files_sha256={str(p.relative_to(ROOT)):sha(p) for p in source_paths},
        new_fceux_replays_by_pilot=0,followup_input_trials=0,
        conclusion='Early free-force and k6/k7 integer-speed gate verified. k1/k2 preserve fractional forward gains but lose separation and leave the ledge at6951, missing inherited A6952. No changed correct8-1 by8000. Positive prefixes retained for separately defined finite repair; no full-run gain or global optimality claim.')
    outputs = {'evidence/pilot-entries.csv':csv_blob(entries),
               'evidence/pilot-checkpoints.csv':csv_blob(checkpoints),'evidence/pilot-summary.json':blob(summary)}
    for name,data in outputs.items():
        path = HERE/name
        if args.write: path.write_bytes(data)
        else: assert path.read_bytes()==data,name
    print('E042 pilot:23 pins,9 exact movies,3780 movement comparisons,592 historical values,10 full-RAM/target pairs passed; no gameplay run.')


if __name__ == '__main__': main()
