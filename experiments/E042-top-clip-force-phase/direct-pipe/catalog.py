#!/usr/bin/env python3
"""Check saved four tall-pipe outcomes."""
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
    run=ROOT/'local/experiments/E042/direct-pipe-001';obs=ROOT/'local/experiments/E042/direct-pipe-observed-001'
    m=json.loads((run/'run.json').read_text());o=json.loads((obs/'observation.json').read_text());commit=m['source']['commit']
    assert m['status']==o['status']=='complete' and commit.startswith('7ebfbac') and not m['source']['dirty']
    for name,digest in json.loads((HERE/'definition.json').read_text())['files_sha256'].items():
        if name in [str((HERE/f).relative_to(ROOT)) for f in ('README.md','results.csv')]:raw=subprocess.check_output(['git','show',commit+':'+name],cwd=ROOT)
        else:raw=(ROOT/name).read_bytes()
        assert hashlib.sha256(raw).hexdigest()==digest,name
    for name,digest in o['outputs_sha256'].items():assert sha(obs/name)==digest,name
    assert o['source_run_sha256']==sha(run/'run.json')
    config=json.loads((HERE/'config.json').read_text());manifest=json.loads((HERE/'inputs.json').read_text());plan=json.loads((HERE/'plan.json').read_text());saved=json.loads((HERE/'candidates/manifest.json').read_text())
    assert m['config']==config and m['hashes_sha256']['config']==sha(HERE/'config.json')
    spec=importlib.util.spec_from_file_location('e042_pipe_catalog_harness',ROOT/'scripts/try_inputs.py');h=importlib.util.module_from_spec(spec);spec.loader.exec_module(h)
    raw,lines,indices,inputs=h.read_movie(ROOT/manifest['parent']['path']);assert hashlib.sha256(raw).hexdigest()==manifest['parent']['sha256']==m['hashes_sha256']['movie']
    job=h.validate_config(config,inputs);job.update(rom=m['rom'],out=str(run),inputs=inputs);assert (run/'job.lua').read_text()=='return '+h.lua_value(job)+'\n'
    for trial in config['trials']:
        name=trial['id'];out=h.edited_movie(lines,indices,trial);digest=hashlib.sha256(out).hexdigest()
        assert digest==next(r['sha256'] for r in manifest['movies'] if r['trial_id']==name)==m['candidate_sha256'][name+'.fm2']
        assert (run/'candidates'/f'{name}.fm2').read_bytes()==out
    trace=rows(obs/'checkpoints.csv');ix={(r['trial_id'],int(r['frame'])):r for r in trace};assert len(ix)==len(trace)==5*956
    fields=[k for k in trace[0] if k not in ('trial_id','frame')];assert len(fields)==51
    for path,digest in json.loads((HERE/'source-evidence.json').read_text())['files_sha256'].items():assert sha(ROOT/path)==digest,path
    prior=ROOT/plan['source_observer'];old={int(r['frame']):r for r in rows(prior/'checkpoints.csv') if r['trial_id']=='upper-a6901' and int(r['frame'])>7044}
    for f in range(7045,8001):assert all(old[f][k]==ix['baseline',f][k]==ix['noop',f][k] for k in fields),f
    for r in rows(HERE/'evidence/controls.csv'):assert all(r[k]==old[int(r['frame'])][k] for k in fields)
    original={r['trial_id']:r['ram_hex'] for r in rows(run/'observations.csv')};terminal={r['trial_id']:r['ram_hex'] for r in rows(obs/'terminal.csv')}
    assert original==terminal and len(original)==5 and all(len(bytes.fromhex(v))==2048 for v in original.values())
    oldram={int(r['frame']):r['ram_hex'] for r in rows(prior/'geometry-ram.csv') if r['trial_id']=='upper-a6901'}
    ram={(r['trial_id'],int(r['frame'])):bytes.fromhex(r['ram_hex']) for r in rows(obs/'geometry-ram.csv')};assert len(ram)==330
    assert (obs/'branch-ram.hex').read_text().strip()==oldram[7044]
    for f in range(7045,7111):assert ram['baseline',f]==ram['noop',f]==bytes.fromhex(oldram[f])
    targets={};warps={};entries={}
    for r in trace:
        if match(r,plan['target_observer_predicate']):targets.setdefault(r['trial_id'],r['frame'])
        if match(r,plan['correct_warp_predicate']):warps.setdefault(r['trial_id'],r['frame'])
        if match(r,plan['source_entry_predicate']):entries.setdefault(r['trial_id'],r['frame'])
    for r in rows(run/'results.csv'):assert r['target_frame']==targets.get(r['trial_id'],'')
    assert not targets and not warps and not entries
    for f in range(7045,7111):assert ram['baseline',f]==ram['noop',f]
    eref=rows(HERE/'evidence/e017-reference.csv');eix={int(r['frame']):r for r in eref}
    eall={int(r['frame']):r for r in rows(ROOT/'local/experiments/E017/physics-camera-nine-001/trace.csv')}
    assert all(r==eall[int(r['frame'])] for r in eref)
    def ex(r):return int(r['x_page'])*256+int(r['x'])+int(r['x_sub'])/256
    valid=plan['normal_room_predicate'];screening=[];landings=[];body=[]
    def camera(r):return int(r['camera_page'])*256+int(r['camera_x'])
    for trial in config['trials']:
        name=trial['id'];data=[r for r in trace if r['trial_id']==name];end=ix[name,7110];cam=camera(end)
        ground=next((r for r in data if int(r['frame'])>=7059 and r['state']=='0' and match(r,valid)),None)
        hit=next((r for r in data if r['side_timer']=='16'),None)
        death=next((r for r in data if r['engine']=='11'),None)
        peak=max((r for r in data if 7059<=int(r['frame'])<=7110 and match(r,valid)),key=lambda r:x(r)-camera(r))
        if name.startswith('contact-'):
            initial=1151.25 if name=='contact-a' else 1151.0625
            assert (hit['frame'],hit['speed'],hit['y'])==('7059','0','134')
            assert (ground['frame'],ground['y'],ground['speed'],ground['abs_speed'],ground['force'],ground['facing'],ground['moving'],ground['collision'],ground['side_timer'])==('7065','144','0','0','252','2','2','253','16')
            assert x(ground)==initial and camera(ground)==1034
            for f in range(7066,7086):
                r=ix[name,f];b=ram[name,f]
                assert x(r)==initial+(f-7065) and camera(r)==1034
                assert (r['y'],r['state'],r['speed'],r['abs_speed'],r['force'],r['side_timer'])==('144','0','0','0','0','16')
                assert match(r,valid) and b[0x491]==0
                body.append(dict(trial_id=name,frame=f,x=x(r),camera=camera(r),separation=x(r)-camera(r),y=int(r['y']),state=int(r['state']),speed=int(r['speed']),side_timer=int(r['side_timer']),plant_y=b[0xcf],plant_collision=b[0x491]))
            jump=ix[name,7086];assert (jump['state'],jump['y'],jump['yspeed'],jump['saved_pad'])==('1','140','252','193')
            assert x(jump)==initial+21 and camera(jump)==1034
            for f in range(7059,7111):assert match(ix[name,f],valid) and ram[name,f][0x491]==0
            assert (end['speed'],end['abs_speed'],end['y'],end['state'])==('24','24','162','1')
            assert death['frame']==('7193' if name=='contact-a' else '7195')
            landings.append(ground)
        if name=='ordinary':
            assert (ground['frame'],ground['y'],ground['speed'])==('7082','112','40') and x(ground)==1204.3125
            assert hit['frame']=='7095' and hit['y']=='112'
            for f in range(7045,7095):assert ix[name,f]['speed']=='40' and match(ix[name,f],valid)
        screening.append(dict(trial_id=name,first_reset=int(hit['frame']) if hit else '',reset_y=int(hit['y']) if hit else '',
            first_ground_from7059=int(ground['frame']) if ground else '',ground_x=x(ground) if ground else '',ground_y=int(ground['y']) if ground else '',ground_speed=int(ground['speed']) if ground else '',
            x7110=x(end),camera7110=cam,separation7110=x(end)-cam,y7110=int(end['y']),state7110=int(end['state']),speed7110=int(end['speed']),facing7110=int(end['facing']),cached7110=int(end['abs_speed']),
            delta_x_vs_e017=x(end)-ex(eix[7110]),max_separation7059_7110=x(peak)-camera(peak),max_separation_frame=int(peak['frame']),
            first_death=int(death['frame']) if death else '',source_entry='',correct_warp='',correct_8_1=''))
    assert len(saved['movies'])==3 and {r['trial_id'] for r in saved['movies']}=={'ordinary','contact-a','contact-b'}
    for candidate in saved['movies']:
        name=candidate['trial_id'];raw=(ROOT/candidate['path']).read_bytes();assert raw==(run/'candidates'/f'{name}.fm2').read_bytes()
        assert hashlib.sha256(raw).hexdigest()==candidate['sha256']!=manifest['parent']['sha256']
    assert len(saved['retained_landings'])==2
    for state in saved['retained_landings']:
        name=state['trial_id'];assert state['frame']==7065 and state['state']==ix[name,7065]
        assert (ROOT/state['ram_path']).read_bytes()==ram[name,7065]
        assert hashlib.sha256(ram[name,7065]).hexdigest()==state['ram_sha256']
        assert state['movie_sha256']==next(r['sha256'] for r in saved['movies'] if r['trial_id']==name)
    compact=[r for r in trace if r['trial_id']!='baseline' and (7045<=int(r['frame'])<=7110 or int(r['frame']) in (7193,7195,7343,8000))]
    summary=dict(id='E042',arm='direct-pipe',status='partial_gain',source_commit=commit,source_dirty=False,explicit_entries=4,unique_histories=4,contact_entries=2,ordinary_control=1,explicit_noop=1,
        automatic_harness_controls=2,automatic_observer_controls=2,historical_trace_values=48756,noop_trace_values=48756,full_snapshots=330,prior_branch_ram_match=True,prior_full_snapshot_pairs=66,
        full_noop_snapshot_pairs=66,terminal_ram_pairs=5,target_frame_pairs=5,selected_candidates=saved['movies'],retained_landings=saved['retained_landings'],outcomes=screening,
        interpretation='Both contact launches pass the premature side gate, reset at7059/Y134 and land7065/Y144 exactly. Twenty B-only frames supply twenty+1px corrections with camera1034 and sideTimer16. FreshA7086 is accepted safely past the plant. Contact-a reaches7110X1197.5/separation150.5/raw24,28.875px behind E017; contact-b is0.1875px behind a. Ordinary passage keeps40 until the next pipe7095 and lands7082/Y112, retaining a useful faster route with separation112. No inherited tail reaches sourcepipe/correctwarp/8-1; contacts later die7193/7195.',
        retention='Full original-start movies preserve both body landings and ordinary passage. RAM7065 is diagnostic2048-byte CPU RAM, not a full serialized machine state; recreate a full native savestate by replaying the pinned movie from start through7065. The measured collision/ejection path warrants separately defined faster recovery; none was run here.',
        qualification='Native-only for these four new histories. Previous parent FCEUX verification is not verification of this continuation. Actual offset recovery is a partial setup, not a comparable next-section gain.',
        source_files_sha256={str(p.relative_to(ROOT)):sha(p) for p in (run/'run.json',obs/'observation.json',obs/'checkpoints.csv',obs/'geometry-ram.csv',obs/'terminal.csv',obs/'branch-ram.hex')})
    return {'evidence/summary.json':encode(summary),'evidence/screening.csv':csv_bytes(screening),'evidence/selected-checkpoints.csv':csv_bytes(compact),'evidence/landings.csv':csv_bytes(landings),'evidence/body-corrections.csv':csv_bytes(body)}

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--write',action='store_true');a=p.parse_args()
    for name,raw in build().items():
        if a.write:(HERE/name).write_bytes(raw)
        else:assert (HERE/name).read_bytes()==raw,name
    print('E042 direct pipe:4 histories,48756 historical values,330 snapshots,5 terminal/target pairs,3 movies and2 exact landings checked; no gameplay.')
