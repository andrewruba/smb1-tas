#!/usr/bin/env python3
"""Check saved eight gap/contact outcomes."""
import argparse,csv,hashlib,importlib.util,io,json,subprocess
from pathlib import Path
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def rows(p):
    with p.open() as f:return list(csv.DictReader(f))
def encode(v):return (json.dumps(v,indent=2)+'\n').encode()
def csv_bytes(rs):
    out=io.StringIO();w=csv.DictWriter(out,fieldnames=list(rs[0]),lineterminator='\n');w.writeheader();w.writerows(rs);return out.getvalue().encode()
def x(r):return int(r['xpage'])*256+int(r['x'])+int(r['xsub'])/256
def match(r,p):return all(int(r[k])==v for k,v in p.items())
def build():
    run=ROOT/'local/experiments/E042/direct-gap-001';obs=ROOT/'local/experiments/E042/direct-gap-observed-001'
    m=json.loads((run/'run.json').read_text());o=json.loads((obs/'observation.json').read_text());commit=m['source']['commit']
    assert m['status']==o['status']=='complete' and commit.startswith('81f58cf') and not m['source']['dirty']
    for name,digest in json.loads((HERE/'definition.json').read_text())['files_sha256'].items():
        if name in [str((HERE/f).relative_to(ROOT)) for f in ('README.md','results.csv')]:raw=subprocess.check_output(['git','show',commit+':'+name],cwd=ROOT)
        else:raw=(ROOT/name).read_bytes()
        assert hashlib.sha256(raw).hexdigest()==digest,name
    for name,digest in o['outputs_sha256'].items():assert sha(obs/name)==digest,name
    assert o['source_run_sha256']==sha(run/'run.json')
    config=json.loads((HERE/'config.json').read_text());manifest=json.loads((HERE/'inputs.json').read_text());plan=json.loads((HERE/'plan.json').read_text());saved=json.loads((HERE/'candidates/manifest.json').read_text())
    assert m['config']==config and m['hashes_sha256']['config']==sha(HERE/'config.json')
    spec=importlib.util.spec_from_file_location('e042_gap_catalog_harness',ROOT/'scripts/try_inputs.py');h=importlib.util.module_from_spec(spec);spec.loader.exec_module(h)
    raw,lines,indices,inputs=h.read_movie(ROOT/manifest['parent']['path']);assert hashlib.sha256(raw).hexdigest()==manifest['parent']['sha256']==m['hashes_sha256']['movie']
    job=h.validate_config(config,inputs);job.update(rom=m['rom'],out=str(run),inputs=inputs);assert (run/'job.lua').read_text()=='return '+h.lua_value(job)+'\n'
    for trial in config['trials']:
        name=trial['id'];out=h.edited_movie(lines,indices,trial);digest=hashlib.sha256(out).hexdigest()
        assert digest==next(r['sha256'] for r in manifest['movies'] if r['trial_id']==name)==m['candidate_sha256'][name+'.fm2']
        assert (run/'candidates'/f'{name}.fm2').read_bytes()==out
    trace=rows(obs/'checkpoints.csv');ix={(r['trial_id'],int(r['frame'])):r for r in trace};assert len(ix)==len(trace)==9*1111
    fields=[k for k in trace[0] if k not in ('trial_id','frame')];assert len(fields)==51
    for path,digest in json.loads((HERE/'source-evidence.json').read_text())['files_sha256'].items():assert sha(ROOT/path)==digest,path
    prior=ROOT/plan['source_observer'];old={int(r['frame']):r for r in rows(prior/'checkpoints.csv') if r['trial_id']=='j6853-h3' and int(r['frame'])>6889}
    for f in range(6890,8001):assert all(old[f][k]==ix['baseline',f][k]==ix['noop',f][k] for k in fields),f
    for r in rows(HERE/'evidence/controls.csv'):assert all(r[k]==old[int(r['frame'])][k] for k in fields)
    original={r['trial_id']:r['ram_hex'] for r in rows(run/'observations.csv')};terminal={r['trial_id']:r['ram_hex'] for r in rows(obs/'terminal.csv')}
    assert original==terminal and len(original)==9 and all(len(bytes.fromhex(v))==2048 for v in original.values())
    oldram={int(r['frame']):r['ram_hex'] for r in rows(prior/'geometry-ram.csv') if r['trial_id']=='j6853-h3'}
    ram={(r['trial_id'],int(r['frame'])):bytes.fromhex(r['ram_hex']) for r in rows(obs/'geometry-ram.csv')};assert len(ram)==639
    assert (obs/'branch-ram.hex').read_text().strip()==oldram[6889]
    for f in range(6890,6917):assert ram['baseline',f]==ram['noop',f]==bytes.fromhex(oldram[f])
    targets={};warps={};entries={}
    for r in trace:
        if match(r,plan['target_observer_predicate']):targets.setdefault(r['trial_id'],r['frame'])
        if match(r,plan['correct_warp_predicate']):warps.setdefault(r['trial_id'],r['frame'])
        if match(r,plan['source_entry_predicate']):entries.setdefault(r['trial_id'],r['frame'])
    for r in rows(run/'results.csv'):assert r['target_frame']==targets.get(r['trial_id'],'')
    assert not targets and not warps and not entries
    for f in range(6890,6961):assert ram['baseline',f]==ram['noop',f]
    eref=rows(HERE/'evidence/e017-reference.csv');eix={int(r['frame']):r for r in eref}
    eall={int(r['frame']):r for r in rows(ROOT/'local/experiments/E017/physics-camera-nine-001/trace.csv')}
    assert all(r==eall[int(r['frame'])] for r in eref)
    def ex(r):return int(r['x_page'])*256+int(r['x'])+int(r['x_sub'])/256
    valid=plan['normal_room_predicate'];screening=[]
    for trial in config['trials']:
        name=trial['id'];data=[r for r in trace if r['trial_id']==name];end=ix[name,6940];cam=int(end['camera_page'])*256+int(end['camera_x'])
        ground=next((r for r in data if int(r['frame'])>=6916 and r['state']=='0' and match(r,valid)),None)
        hit=next((r for r in data if r['side_timer']=='16'),None)
        peak=max((r for r in data if 6916<=int(r['frame'])<=6940),key=lambda r:x(r)-int(r['camera_page'])*256-int(r['camera_x']))
        if name.startswith(('h1-','h2-')):
            assert hit['frame']=='6916' and hit['speed']=='0' and hit['y']==('117' if name.startswith('h1-') else '118')
            assert x(hit)==788.25 and ground['frame']=='6931' and ground['y']=='176'
            if '-flip' in name:
                assert ground['speed']=='16' and ground['abs_speed']=='16' and ground['side_timer']=='5'
                assert ix[name,6917]['moving']=='2' and ix[name,6918]['moving']=='2'
                assert ix[name,6935]['side_timer']=='1' and ix[name,6936]['side_timer']=='0'
            if name.endswith('-hop'):assert ix[name,6932]['state']=='1' and ix[name,6932]['yspeed']=='252' and ix[name,6932]['facing']=='2'
        if name=='upper-a6901':
            assert (ground['frame'],ground['y'],ground['speed'])==('6921','112','40') and hit['frame']=='7056'
            for f in range(6940,7056):assert x(ix[name,f])-ex(eall[f])==47.875 and ix[name,f]['speed']=='40'
        screening.append(dict(trial_id=name,first_reset=int(hit['frame']) if hit else '',reset_y=int(hit['y']) if hit else '',
            first_ground_from6916=int(ground['frame']) if ground else '',ground_x=x(ground) if ground else '',ground_y=int(ground['y']) if ground else '',ground_speed=int(ground['speed']) if ground else '',
            x6940=x(end),camera6940=cam,separation6940=x(end)-cam,y6940=int(end['y']),state6940=int(end['state']),speed6940=int(end['speed']),facing6940=int(end['facing']),cached6940=int(end['abs_speed']),
            delta_x_vs_e017=x(end)-ex(eix[6940]),max_separation6916_6940=x(peak)-int(peak['camera_page'])*256-int(peak['camera_x']),max_separation_frame=int(peak['frame']),
            source_entry='',correct_warp='',correct_8_1=''))
    assert len(saved['movies'])==4 and {r['trial_id'] for r in saved['movies']}=={'upper-a6901','h1-rb','h2-flip','h1-flip-hop'}
    for candidate in saved['movies']:
        name=candidate['trial_id'];raw=(ROOT/candidate['path']).read_bytes();assert raw==(run/'candidates'/f'{name}.fm2').read_bytes()
        assert hashlib.sha256(raw).hexdigest()==candidate['sha256']!=manifest['parent']['sha256']
    compact=[r for r in trace if r['trial_id']!='baseline' and (6890<=int(r['frame'])<=6895 or 6913<=int(r['frame'])<=6940 or int(r['frame']) in (6960,8000) or r['trial_id']=='upper-a6901' and 7040<=int(r['frame'])<=7060)]
    summary=dict(id='E042',arm='direct-gap',status='partial_gain',source_commit=commit,source_dirty=False,explicit_entries=8,unique_histories=8,contact_entries=6,upper_control=1,explicit_noop=1,
        automatic_harness_controls=2,automatic_observer_controls=2,historical_trace_values=56661,noop_trace_values=56661,full_snapshots=639,prior_branch_ram_match=True,prior_full_snapshot_pairs=27,
        full_noop_snapshot_pairs=71,terminal_ram_pairs=9,target_frame_pairs=9,selected_candidates=saved['movies'],outcomes=screening,
        interpretation='UpperA6901 lands6921/Y112 and preserves47.875px overE017 through7055 at raw40, then first resets at the tallpipe7056. Six contact entries achieve descending foot-impede6916 and lowerY176 landing6931. Flip modes reach cache16/timer5; freshA6932 is accepted but uses the walking cap. Maximum measured separation121.9375 remains below132. No history reaches the source pipe or correctwarp/8-1 by8000.',
        retention='Upper passage retains the fast route. H1-RB retains more position/speed; H2-flip retains grounded separation; H1-flip-hop retains the airborne facing2 recovery. They are distinct partial states, not verified runtime gains.',
        qualification='Native-only for these eight gap inputs. Original-start verification of the preceding parent does not validate this continuation. Exact geometry and E017 same-frame comparisons are retained; no new trial beyond8.',
        source_files_sha256={str(p.relative_to(ROOT)):sha(p) for p in (run/'run.json',obs/'observation.json',obs/'checkpoints.csv',obs/'geometry-ram.csv',obs/'terminal.csv',obs/'branch-ram.hex')})
    return {'evidence/summary.json':encode(summary),'evidence/screening.csv':csv_bytes(screening),'evidence/selected-checkpoints.csv':csv_bytes(compact)}

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--write',action='store_true');a=p.parse_args()
    for name,raw in build().items():
        if a.write:(HERE/name).write_bytes(raw)
        else:assert (HERE/name).read_bytes()==raw,name
    print('E042 direct gap:8 histories,56661 historical values,639 snapshots,9 terminal/target pairs and4 retained movies checked; no gameplay.')
