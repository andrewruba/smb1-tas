#!/usr/bin/env python3
"""Check archived direct-recovery evidence and selected movies; no gameplay."""
import argparse,csv,hashlib,importlib.util,io,json,subprocess
from pathlib import Path
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
def sha(raw):return hashlib.sha256(raw).hexdigest()
def rows(path):
    with path.open() as f:return list(csv.DictReader(f))
def encode(value):return (json.dumps(value,indent=2)+'\n').encode()
def csv_bytes(rs):
    out=io.StringIO();w=csv.DictWriter(out,fieldnames=list(rs[0]),lineterminator='\n');w.writeheader();w.writerows(rs);return out.getvalue().encode()
def x(r):return int(r['xpage'])*256+int(r['x'])+int(r['xsub'])/256
def match(r,p):return all(int(r[k])==v for k,v in p.items())


def build():
    manifest=json.loads((HERE/'inputs.json').read_text());plan=json.loads((HERE/'plan.json').read_text())
    pins=json.loads((HERE/'definition.json').read_text())['files_sha256']
    histories=rows(HERE/'evidence/controls.csv');saved=json.loads((HERE/'candidates/manifest.json').read_text())
    assert len(saved['movies'])==8
    screening=[];compact=[];sources={};term_pairs=0;target_pairs=0;historical_values=0;noop_values=0
    spec=importlib.util.spec_from_file_location('e042_direct_catalog_harness',ROOT/'scripts/try_inputs.py')
    h=importlib.util.module_from_spec(spec);spec.loader.exec_module(h)
    for parent in manifest['parents']:
        family=parent['id'];branch=parent['branch_frame'];run=ROOT/f'local/experiments/E042/direct-{family}-001';obs=ROOT/f'local/experiments/E042/direct-{family}-observed-001'
        m=json.loads((run/'run.json').read_text());o=json.loads((obs/'observation.json').read_text());commit=m['source']['commit']
        assert m['status']==o['status']=='complete' and commit.startswith('5726123') and not m['source']['dirty']
        if not sources:
            for name,digest in pins.items():
                if name in [str((HERE/f).relative_to(ROOT)) for f in ('README.md','results.csv')]:raw=subprocess.check_output(['git','show',commit+':'+name],cwd=ROOT)
                else:raw=(ROOT/name).read_bytes()
                assert sha(raw)==digest,name
        for name,digest in o['outputs_sha256'].items():assert sha((obs/name).read_bytes())==digest,name
        assert o['source_run_sha256']==sha((run/'run.json').read_bytes())
        config=json.loads((HERE/f'configs/{family}.json').read_text());assert m['config']==config
        assert sha((HERE/f'configs/{family}.json').read_bytes())==m['hashes_sha256']['config']
        raw,lines,indices,inputs=h.read_movie(ROOT/parent['path']);assert sha(raw)==parent['sha256']==m['hashes_sha256']['movie']
        job=h.validate_config(config,inputs);job.update(rom=m['rom'],out=str(run),inputs=inputs)
        assert (run/'job.lua').read_text()=='return '+h.lua_value(job)+'\n'
        for trial in config['trials']:
            name=trial['id'];out=h.edited_movie(lines,indices,trial);digest=sha(out)
            assert digest==next(v['sha256'] for v in manifest['movies'] if v['family']==family and v['trial_id']==name)
            assert digest==m['candidate_sha256'][name+'.fm2'] and out==(run/'candidates'/f'{name}.fm2').read_bytes()
            if name=='noop':assert out==raw
            else:
                selected=next(v for v in saved['movies'] if v['family']==family and v['trial_id']==name)
                assert selected['sha256']==digest!=parent['sha256'] and (ROOT/selected['path']).read_bytes()==out
        trace=rows(obs/'checkpoints.csv');indexed={(r['trial_id'],int(r['frame'])):r for r in trace}
        assert len(indexed)==len(trace)==4*(8000-branch)
        fields=[k for k in trace[0] if k not in ('trial_id','frame')];assert len(fields)==51
        for r in histories:
            if r['trial_id']==family:
                actual=indexed['baseline',int(r['frame'])];assert all(r[k]==actual[k] for k in fields);historical_values+=51
        for f in range(branch+1,8001):
            assert all(indexed['baseline',f][k]==indexed['noop',f][k] for k in fields);noop_values+=51
        original={r['trial_id']:r['ram_hex'] for r in rows(run/'observations.csv')}
        replay={r['trial_id']:r['ram_hex'] for r in rows(obs/'terminal.csv')}
        assert original==replay and len(original)==4 and all(len(bytes.fromhex(v))==2048 for v in original.values());term_pairs+=4
        targets={};warps={};entries={}
        for r in trace:
            name=r['trial_id'];frame=r['frame']
            if match(r,plan['target_observer_predicate']):targets.setdefault(name,frame)
            if match(r,plan['correct_warp_predicate']):warps.setdefault(name,frame)
            if match(r,plan['source_entry_predicate']):entries.setdefault(name,frame)
        for r in rows(run/'results.csv'):assert r['target_frame']==targets.get(r['trial_id'],'');target_pairs+=1
        assert not targets and not warps and not entries
        for trial in ('noop','rb','rba1'):
            data=[r for r in trace if r['trial_id']==trial];end=indexed[trial,6843];cam=int(end['camera_page'])*256+int(end['camera_x'])
            drop=next(r for r in data if int(r['frame'])>6900 and r['state']=='2')
            hit=next(r for r in data if int(r['frame'])>6843 and r['side_timer']=='16')
            assert end['y']=='112' and end['state']=='0' and end['speed']=='40'
            assert hit['y']=='132' and hit['speed']=='0'
            if trial!='noop':assert drop['frame']=='6907' and hit['frame']=='6916'
            screening.append(dict(family=family,trial_id=trial,branch_frame=branch,x6843=x(end),camera6843=cam,
                separation6843=x(end)-cam,speed6843=40,y6843=112,state6843=0,
                delta_x_vs_e017=x(end)-558.9375,delta_x_vs_parent=x(end)-x(indexed['baseline',6843]),
                first_gap_drop=int(drop['frame']),drop_x=x(drop),drop_y=int(drop['y']),
                first_later_reset=int(hit['frame']),reset_x=x(hit),reset_y=int(hit['y']),
                source_entry='',correct_warp='',correct_8_1='',terminal_pointer=indexed[trial,8000]['pointer']))
            for r in data:
                f=int(r['frame'])
                if f<=6808 or f in (6843,8000) or 6898<=f<=6918 or f in (int(drop['frame'])-1,int(drop['frame']),int(hit['frame'])-1,int(hit['frame'])):
                    compact.append(dict(family=family,**r))
        sources[family]=dict(source_commit=commit,source_dirty=False,branch_frame=branch,
            files_sha256={str(p.relative_to(ROOT)):sha(p.read_bytes()) for p in (run/'run.json',obs/'observation.json',obs/'checkpoints.csv',obs/'terminal.csv',obs/'branch-ram.hex')})
    assert historical_values==10710 and term_pairs==target_pairs==16
    summary=dict(id='E042',arm='direct-recovery',status='partial_gain',explicit_entries=12,unique_histories=12,changed_entries=8,explicit_controls=4,
        automatic_harness_controls=8,automatic_observer_controls=8,branch_frames=[6790,6791],mutation_end=6843,end_frame=8000,
        historical_control_values=historical_values,full_noop_trace_values=noop_values,terminal_ram_pairs=term_pairs,target_frame_pairs=target_pairs,
        outcomes=screening,selected_candidates=saved['movies'],sources=sources,
        interpretation='All eight changed recoveries reach6843 groundedY112/raw40 withX605.25..606.8125, improvingE017 by46.3125..47.875px; camera separation112..112.8125 is unresolved. Inherited suffixes walk off the earlier gap6907 and side-hit6916/Y132, so none reaches the source pipe or correct warp/8-1 by8000. Native partial setup only; no runtime saving or independent verification of recovery inputs claimed.',
        geometry='First gap: support ends atX767, right support begins800. Left-foot+3 loses support at integerX765; right-side+13 reaches800 at integerX787; right-foot+12 reaches800 at788. Best path is grounded6900..6906 and falls6907. An ordinary next jump or descending foot-contact repair requires a separate finite definition.')
    return {'evidence/summary.json':encode(summary),'evidence/screening.csv':csv_bytes(screening),'evidence/selected-checkpoints.csv':csv_bytes(compact)}


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--write',action='store_true');a=p.parse_args()
    for name,raw in build().items():
        if a.write:(HERE/name).write_bytes(raw)
        else:assert (HERE/name).read_bytes()==raw,name
    print('E042 direct recovery:12 exact histories,10710 historical values,16 full RAM/target pairs and8 selected movies checked; no gameplay.')
