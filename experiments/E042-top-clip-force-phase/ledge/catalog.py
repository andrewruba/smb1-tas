#!/usr/bin/env python3
"""Check/archive the completed four-entry ledge stage; no gameplay."""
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
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
COMMIT='112ecbb9281af65009a395efe4b0e067aa71bafe'


def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def digest(b):return hashlib.sha256(b).hexdigest()
def read(p):return json.loads(p.read_text())
def rows(p):return list(csv.DictReader(p.open()))
def module(name,p):
    spec=importlib.util.spec_from_file_location(name,p);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m
def csv_blob(rs):
    s=io.StringIO(newline='');w=csv.DictWriter(s,fieldnames=list(rs[0]),lineterminator='\n');w.writeheader();w.writerows(rs);return s.getvalue().encode()
def position(r):return r['xpage']*256+r['x']+r['xsub']/256


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--write',action='store_true');args=p.parse_args()
    definition=read(HERE/'definition.json');pins=definition['files_sha256'];assert len(pins)==18
    git=lambda name:subprocess.check_output(['git','-C',str(ROOT),'show',f'{COMMIT}:{name}'])
    assert git(str((HERE/'definition.json').relative_to(ROOT)))==(HERE/'definition.json').read_bytes()
    for name,expected in pins.items():
        raw=(ROOT/name).read_bytes() if name.startswith(('external/','roms/')) else git(name)
        assert digest(raw)==expected,name
        if name!=str((HERE/'README.md').relative_to(ROOT)):assert sha(ROOT/name)==expected,name
    for name,data in module('ledge_generator',HERE/'generate.py').build().items():assert (HERE/name).read_bytes()==data,name
    h=module('ledge_harness',ROOT/'scripts/try_inputs.py');inputs=read(HERE/'inputs.json');plan=read(HERE/'plan.json')
    expected={(r['family'],r['trial_id']):r['sha256'] for r in inputs['movies']}
    worker=ROOT/'experiments/E026-collision-discovery/observe.lua'
    watches={k:int(a,16) for k,a in re.findall(r"\{'(\w+)',(0x[0-9a-f]+)\}",worker.read_text())};assert len(watches)==51
    entries,checkpoints,sources,outputs=[],[],[],{}
    reference=defaultdict(dict)
    for row in rows(ROOT/'local/experiments/E042/pilot-observed-001/checkpoints.csv'):
        if row['trial_id']=='baseline':reference[int(row['frame'])]={k:int(v) for k,v in row.items() if k!='trial_id'}
    for family in ('k1','k2'):
        run=ROOT/f'local/experiments/E042/ledge-{family}-001';obs=ROOT/f'local/experiments/E042/ledge-{family}-observed-001'
        source,observation=read(run/'run.json'),read(obs/'observation.json')
        assert source['status']==observation['status']=='complete' and source['source']==dict(commit=COMMIT,dirty=False)
        assert (run/'complete.txt').read_text()==(obs/'complete.txt').read_text()=='ok\n'
        parent=ROOT/next(r['path'] for r in plan['parents'] if r['id']==family);config=read(HERE/f'configs/{family}.json')
        assert config==source['config']
        paths=dict(movie=parent,config=HERE/f'configs/{family}.json',rom=Path(source['rom']),runner=ROOT/'external/nesl/build/nesl',driver=ROOT/'scripts/try_inputs.py',worker=ROOT/'scripts/try_inputs.lua')
        assert source['hashes_sha256']=={k:sha(v) for k,v in paths.items()}
        _,lines,indices,pads=h.read_movie(parent);job=h.validate_config(config,pads);job.update(rom=source['rom'],out=str(run),inputs=pads)
        assert (run/'job.lua').read_text()=='return '+h.lua_value(job)+'\n'
        assert observation['source_run_sha256']==sha(run/'run.json') and observation['job_sha256']==sha(run/'job.lua')
        assert observation['driver_sha256']==sha(HERE/'observe.py') and observation['worker_sha256']==sha(worker)
        assert observation['runner_sha256']==sha(paths['runner']) and observation['branch_ram_sha256']==sha(obs/'branch-ram.hex')
        for name,d in observation['outputs_sha256'].items():assert sha(obs/name)==d
        native={r['trial_id']:bytes.fromhex(r['ram_hex']) for r in rows(run/'observations.csv')}
        replay={r['trial_id']:bytes.fromhex(r['ram_hex']) for r in rows(obs/'terminal.csv')}
        assert native==replay and len(native)==3 and native['baseline']==native['noop']
        traces=defaultdict(dict)
        for row in rows(obs/'checkpoints.csv'):
            ident=row.pop('trial_id');traces[ident][int(row['frame'])]={k:int(v) for k,v in row.items()}
        assert traces['baseline']==traces['noop'] and set(traces)==set(native)
        results={r['trial_id']:r for r in rows(run/'results.csv')}
        for ident,trace in traces.items():
            assert list(trace)==list(range(6951,8001)) and len(native[ident])==2048
            assert all(trace[8000][k]==native[ident][a] for k,a in watches.items())
            assert digest(native[ident])==results[ident]['ram_sha256']
            target=next((f for f,r in trace.items() if all(r[k]==v for k,v in dict(world=7,level=0,mode=1,task=3,engine=8,area_type=1,pointer=48,entrance=0).items())),None)
            assert target is None and results[ident]['target_frame']==''
        for r in rows(HERE/'evidence/controls.csv'):
            if r['trial_id']==family:assert all(int(v)==traces['baseline'][int(r['frame'])][k] for k,v in r.items() if k!='trial_id')
        assert observation['historical_values']==204 and observation['historical_mismatches']==0
        assert observation['terminal_ram_pairs']==observation['target_frame_pairs']==3
        changed=traces['a6951'];assert changed[6951]['y']==107 and changed[6951]['state']==1
        lead=0.125 if family=='k1' else 0.3125
        assert all(position(changed[f])-position(reference[f])==lead and changed[f]['speed']==40 for f in range(6951,6984))
        assert changed[6983]['state']==2 and reference[6983]['state']==0 and changed[6984]['state']==2
        for trial in config['trials']:
            ident=trial['id'];raw=h.edited_movie(lines,indices,trial);assert raw==(run/f'candidates/{ident}.fm2').read_bytes()
            assert digest(raw)==expected[family,ident]==source['candidate_sha256'][ident+'.fm2']
            trace=traces[ident]
            entries.append(dict(family=family,trial_id=ident,movie_sha256=digest(raw),target_frame=None,
                terminal_ram_sha256=digest(native[ident]),jump6951_y=trace[6951]['y'],jump6951_state=trace[6951]['state'],
                x6983=position(trace[6983]),state6983=trace[6983]['state'],x7141=position(trace[7141]),y7141=trace[7141]['y']))
            for frame in (6951,6952,6971,6972,6982,6983,6984,6991,7141,7163,7238,7933,8000):checkpoints.append(dict(family=family,trial_id=ident,**trace[frame]))
            if ident=='a6951':outputs[f'candidates/{family}-a6951.fm2']=raw
        paths=[run/n for n in ('run.json','job.lua','results.csv','observations.csv','complete.txt')]+[obs/n for n in ('observation.json','checkpoints.csv','terminal.csv','summary.csv','branch-ram.hex','complete.txt')]
        sources.append(dict(family=family,source=source['source'],files_sha256={str(p.relative_to(ROOT)):sha(p) for p in paths}))
    summary=dict(status='first_ledge_fixed_second_ledge_unrepaired',source_commit=COMMIT,source_dirty=False,
        definition_pins=18,explicit_entries=4,changed_entries=2,unchanged_reobservations=4,harness_controls=4,observer_controls=4,
        historical_values=408,historical_mismatches=0,full_terminal_ram_pairs=6,target_frame_pairs=6,
        source_reference_trace_sha256=sha(ROOT/'local/experiments/E042/pilot-observed-001/checkpoints.csv'),sources=sources,
        conclusion='A6951 starts both jumps and preserves original fractional X leads/raw40 through6983. Both then step off the next ledge before inherited A6984 and hit the wall6991. Neither reaches the source pipe or8-1 by8000. No additional input trial or runtime gain.')
    outputs.update({'evidence/results.json':(json.dumps(summary,indent=2)+'\n').encode(),'evidence/entries.csv':csv_blob(entries),'evidence/checkpoints.csv':csv_blob(checkpoints)})
    for name,data in outputs.items():
        p=HERE/name
        if args.write:p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(data)
        else:assert p.read_bytes()==data,name
    print('E042 ledge:18 pins,4 exact movies,408 historical values,6 full RAM/target pairs and retained leads verified; no gameplay run.')


if __name__=='__main__':main()
