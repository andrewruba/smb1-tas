#!/usr/bin/env python3
"""Check saved two second-pipe outcomes."""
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
    run=ROOT/'local/experiments/E042/ordinary-second-pipe-001';obs=ROOT/'local/experiments/E042/ordinary-second-pipe-observed-001'
    m=json.loads((run/'run.json').read_text());o=json.loads((obs/'observation.json').read_text());commit=m['source']['commit']
    assert m['status']==o['status']=='complete' and commit.startswith('427aaf3') and not m['source']['dirty']
    for name,digest in json.loads((HERE/'definition.json').read_text())['files_sha256'].items():
        if name in [str((HERE/f).relative_to(ROOT)) for f in ('README.md','results.csv')]:raw=subprocess.check_output(['git','show',commit+':'+name],cwd=ROOT)
        else:raw=(ROOT/name).read_bytes()
        assert hashlib.sha256(raw).hexdigest()==digest,name
    for name,digest in o['outputs_sha256'].items():assert sha(obs/name)==digest,name
    assert o['source_run_sha256']==sha(run/'run.json')
    config=json.loads((HERE/'config.json').read_text());manifest=json.loads((HERE/'inputs.json').read_text());plan=json.loads((HERE/'plan.json').read_text());saved=json.loads((HERE/'candidates/manifest.json').read_text())
    assert m['config']==config and m['hashes_sha256']['config']==sha(HERE/'config.json')
    spec=importlib.util.spec_from_file_location('e042_second_pipe_catalog_harness',ROOT/'scripts/try_inputs.py');h=importlib.util.module_from_spec(spec);spec.loader.exec_module(h)
    raw,lines,indices,inputs=h.read_movie(ROOT/manifest['parent']['path']);assert hashlib.sha256(raw).hexdigest()==manifest['parent']['sha256']==m['hashes_sha256']['movie']
    job=h.validate_config(config,inputs);job.update(rom=m['rom'],out=str(run),inputs=inputs);assert (run/'job.lua').read_text()=='return '+h.lua_value(job)+'\n'
    for trial in config['trials']:
        name=trial['id'];out=h.edited_movie(lines,indices,trial);digest=hashlib.sha256(out).hexdigest()
        assert digest==next(r['sha256'] for r in manifest['movies'] if r['trial_id']==name)==m['candidate_sha256'][name+'.fm2']
        assert (run/'candidates'/f'{name}.fm2').read_bytes()==out
    trace=rows(obs/'checkpoints.csv');ix={(r['trial_id'],int(r['frame'])):r for r in trace};assert len(ix)==len(trace)==3*918
    fields=[k for k in trace[0] if k not in ('trial_id','frame')];assert len(fields)==51
    for path,digest in json.loads((HERE/'source-evidence.json').read_text())['files_sha256'].items():assert sha(ROOT/path)==digest,path
    prior=ROOT/plan['source_observer'];old={int(r['frame']):r for r in rows(prior/'checkpoints.csv') if r['trial_id']=='ordinary' and int(r['frame'])>7082}
    for f in range(7083,8001):assert all(old[f][k]==ix['baseline',f][k]==ix['noop',f][k] for k in fields),f
    for r in rows(HERE/'evidence/controls.csv'):assert all(r[k]==old[int(r['frame'])][k] for k in fields)
    original={r['trial_id']:r['ram_hex'] for r in rows(run/'observations.csv')};terminal={r['trial_id']:r['ram_hex'] for r in rows(obs/'terminal.csv')}
    assert original==terminal and len(original)==3 and all(len(bytes.fromhex(v))==2048 for v in original.values())
    oldram={int(r['frame']):r['ram_hex'] for r in rows(prior/'geometry-ram.csv') if r['trial_id']=='ordinary'}
    ram={(r['trial_id'],int(r['frame'])):bytes.fromhex(r['ram_hex']) for r in rows(obs/'geometry-ram.csv')};assert len(ram)==177
    assert (obs/'branch-ram.hex').read_text().strip()==oldram[7082]
    for f in range(7083,7111):assert ram['baseline',f]==ram['noop',f]==bytes.fromhex(oldram[f])
    targets={};warps={};entries={}
    for r in trace:
        if match(r,plan['target_observer_predicate']):targets.setdefault(r['trial_id'],r['frame'])
        if match(r,plan['correct_warp_predicate']):warps.setdefault(r['trial_id'],r['frame'])
        if match(r,plan['source_entry_predicate']):entries.setdefault(r['trial_id'],r['frame'])
    for r in rows(run/'results.csv'):assert r['target_frame']==targets.get(r['trial_id'],'')
    assert not targets and not warps and not entries
    for f in range(7083,7142):assert ram['baseline',f]==ram['noop',f]
    eref=rows(HERE/'evidence/e017-reference.csv');eix={int(r['frame']):r for r in eref}
    eall={int(r['frame']):r for r in rows(ROOT/'local/experiments/E042/pilot-observed-001/checkpoints.csv') if r['trial_id']=='k0'}
    assert all(r==eall[int(r['frame'])] for r in eref)
    screening=[]
    def camera(r):return int(r['camera_page'])*256+int(r['camera_x'])
    for trial in config['trials']:
        name=trial['id'];data=[r for r in trace if r['trial_id']==name];end=ix[name,7141]
        ground=next((r for r in data if int(r['frame'])>=7095 and r['state']=='0' and match(r,plan['normal_room_predicate'])),None)
        hit=next((r for r in data if r['side_timer']=='16'),None)
        death=next((r for r in data if r['engine']=='11'),None)
        pointer=next((r for r in data if r['pointer']!='47'),None)
        if name=='prep-j7084-h14':
            assert (ix[name,7083]['speed'],ix[name,7083]['force'])==('39','164')
            assert (ix[name,7084]['speed'],ix[name,7084]['force'],ix[name,7084]['y'],ix[name,7084]['state'])==('40','108','107','1')
            assert (ground['frame'],ground['y'],ground['speed'],ground['force'])==('7111','64','40','132') and x(ground)==1276.75
            assert camera(ground)==1164
            for f,y in ((7099,51),(7101,48),(7103,47),(7105,49),(7107,53)):
                b=ram[name,f];assert int(ix[name,f]['y'])==y and b[0xd0]==72 and b[0x492]==0
            for f in range(7084,7134):assert ix[name,f]['speed']=='40' and ix[name,f]['engine']=='8'
            assert (hit['frame'],hit['y'],hit['speed'])==('7134','136','0') and x(hit)==1333.25
            assert pointer['frame']=='7132' and pointer['pointer']=='66' and camera(pointer)==1217
            assert (end['y'],end['state'],end['speed'],end['pointer'])==('147','2','2','66') and x(end)==1330.5625 and camera(end)==1222
            assert death['frame']=='7233'
        screening.append(dict(trial_id=name,first_reset=int(hit['frame']) if hit else '',reset_y=int(hit['y']) if hit else '',first_ground_from7095=int(ground['frame']) if ground else '',ground_x=x(ground) if ground else '',ground_y=int(ground['y']) if ground else '',ground_speed=int(ground['speed']) if ground else '',x7141=x(end),camera7141=camera(end),separation7141=x(end)-camera(end),y7141=int(end['y']),state7141=int(end['state']),speed7141=int(end['speed']),facing7141=int(end['facing']),cached7141=int(end['abs_speed']),pointer7141=int(end['pointer']),delta_x_vs_e017=x(end)-x(eix[7141]),first_pointer_not47=int(pointer['frame']) if pointer else '',first_death=int(death['frame']) if death else '',source_entry='',correct_warp='',correct_8_1=''))
    assert len(saved['movies'])==1 and saved['movies'][0]['trial_id']=='prep-j7084-h14'
    candidate=saved['movies'][0];name=candidate['trial_id'];raw=(ROOT/candidate['path']).read_bytes()
    assert raw==(run/'candidates'/f'{name}.fm2').read_bytes() and hashlib.sha256(raw).hexdigest()==candidate['sha256']!=manifest['parent']['sha256']
    landing=saved['landing'];assert landing['frame']==7111 and landing['state']==ix[name,7111]
    assert (ROOT/landing['ram_path']).read_bytes()==ram[name,7111] and hashlib.sha256(ram[name,7111]).hexdigest()==landing['ram_sha256']
    compact=[r for r in trace if r['trial_id']!='baseline' and (7083<=int(r['frame'])<=7141 or int(r['frame']) in (7163,7233,7238,7343,7933,8000))]
    summary=dict(id='E042',arm='ordinary-second-pipe',status='partial_gain',source_commit=commit,source_dirty=False,explicit_entries=2,unique_histories=2,changed_entries=1,explicit_noop=1,automatic_harness_controls=2,automatic_observer_controls=2,historical_trace_values=46818,noop_trace_values=46818,full_snapshots=177,prior_branch_ram_match=True,prior_full_snapshot_pairs=28,full_noop_snapshot_pairs=59,terminal_ram_pairs=3,target_frame_pairs=3,selected_candidates=saved['movies'],retained_landing=landing,outcomes=screening,
        interpretation='The exact fresh jump clears the second pipe and plant; measured overlapY51/48/47/49/53 and7111 top landingX1276.75/Y64/raw40 match source predictions. Speed40 persists through7133. Subsequent inherited drop lets camera exceed1216 on7132 and changes pointer47 to66 before the7134 destination-pipe collision atY136. At7141 Mario is ahead inX but has pointer66,low speed and incompatible geometry. The full inherited suffix dies7233; no sourceentry/correctwarp/8-1.',
        retention='Complete original-start movie preserves the useful faster upper passage and measured7111 top state. CPU RAM is diagnostic only; reconstruct any complete native savestate by original-start replay. No additional jump/contact/recovery variant was run.',qualification='Native-only for these two histories. Previous contact-a FCEUX verification is not verification of this distinct ordinary continuation. This is a partial route, not a runtime gain.',source_files_sha256={str(q.relative_to(ROOT)):sha(q) for q in (run/'run.json',obs/'observation.json',obs/'checkpoints.csv',obs/'geometry-ram.csv',obs/'terminal.csv',obs/'branch-ram.hex')})
    return {'evidence/summary.json':encode(summary),'evidence/screening.csv':csv_bytes(screening),'evidence/selected-checkpoints.csv':csv_bytes(compact),'evidence/landing.csv':csv_bytes([landing['state']])}

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--write',action='store_true');a=p.parse_args()
    for name,raw in build().items():
        if a.write:(HERE/name).write_bytes(raw)
        else:assert (HERE/name).read_bytes()==raw,name
    print('E042 second pipe:2 histories,46818 historical values,177 snapshots,3 terminal/target pairs and exact retained top landing checked; no gameplay.')
