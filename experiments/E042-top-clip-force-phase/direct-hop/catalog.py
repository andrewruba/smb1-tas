#!/usr/bin/env python3
"""Check saved seven-hop results and actual enemy/ground transitions."""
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
    run=ROOT/'local/experiments/E042/direct-hop-001';obs=ROOT/'local/experiments/E042/direct-hop-observed-001'
    m=json.loads((run/'run.json').read_text());o=json.loads((obs/'observation.json').read_text());commit=m['source']['commit']
    assert m['status']==o['status']=='complete' and commit.startswith('b9998ca') and not m['source']['dirty']
    for name,digest in json.loads((HERE/'definition.json').read_text())['files_sha256'].items():
        if name in [str((HERE/f).relative_to(ROOT)) for f in ('README.md','results.csv')]:raw=subprocess.check_output(['git','show',commit+':'+name],cwd=ROOT)
        else:raw=(ROOT/name).read_bytes()
        assert hashlib.sha256(raw).hexdigest()==digest,name
    for name,digest in o['outputs_sha256'].items():assert sha(obs/name)==digest,name
    assert o['source_run_sha256']==sha(run/'run.json')
    config=json.loads((HERE/'config.json').read_text());manifest=json.loads((HERE/'inputs.json').read_text());plan=json.loads((HERE/'plan.json').read_text());saved=json.loads((HERE/'candidates/manifest.json').read_text())
    assert m['config']==config and m['hashes_sha256']['config']==sha(HERE/'config.json')
    spec=importlib.util.spec_from_file_location('e042_hop_catalog_harness',ROOT/'scripts/try_inputs.py');h=importlib.util.module_from_spec(spec);spec.loader.exec_module(h)
    raw,lines,indices,inputs=h.read_movie(ROOT/manifest['parent']['path']);assert hashlib.sha256(raw).hexdigest()==manifest['parent']['sha256']==m['hashes_sha256']['movie']
    job=h.validate_config(config,inputs);job.update(rom=m['rom'],out=str(run),inputs=inputs);assert (run/'job.lua').read_text()=='return '+h.lua_value(job)+'\n'
    for trial in config['trials']:
        name=trial['id'];out=h.edited_movie(lines,indices,trial);digest=hashlib.sha256(out).hexdigest()
        assert digest==next(r['sha256'] for r in manifest['movies'] if r['trial_id']==name)==m['candidate_sha256'][name+'.fm2']
        assert (run/'candidates'/f'{name}.fm2').read_bytes()==out
    trace=rows(obs/'checkpoints.csv');ix={(r['trial_id'],int(r['frame'])):r for r in trace};assert len(ix)==len(trace)==8*1157
    fields=[k for k in trace[0] if k not in ('trial_id','frame')];assert len(fields)==51
    for path,digest in json.loads((HERE/'source-evidence.json').read_text())['files_sha256'].items():assert sha(ROOT/path)==digest,path
    prior=ROOT/plan['source_observer'];old={int(r['frame']):r for r in rows(prior/'checkpoints.csv') if r['trial_id']=='rba1' and int(r['frame'])>6843}
    for f in range(6844,8001):assert all(old[f][k]==ix['baseline',f][k]==ix['noop',f][k] for k in fields),f
    for r in rows(HERE/'evidence/controls.csv'):assert all(r[k]==old[int(r['frame'])][k] for k in fields)
    original={r['trial_id']:r['ram_hex'] for r in rows(run/'observations.csv')};terminal={r['trial_id']:r['ram_hex'] for r in rows(obs/'terminal.csv')}
    assert original==terminal and len(original)==8 and all(len(bytes.fromhex(v))==2048 for v in original.values())
    oldram={int(r['frame']):r['ram_hex'] for r in rows(prior/'geometry-ram.csv') if r['trial_id']=='rba1'}
    ram={(r['trial_id'],int(r['frame'])):bytes.fromhex(r['ram_hex']) for r in rows(obs/'geometry-ram.csv')};assert len(ram)==584
    assert (obs/'branch-ram.hex').read_text().strip()==oldram[6843]
    for f in range(6844,6917):assert ram['baseline',f]==ram['noop',f]==bytes.fromhex(oldram[f])
    targets={};warps={};entries={}
    for r in trace:
        if match(r,plan['target_observer_predicate']):targets.setdefault(r['trial_id'],r['frame'])
        if match(r,plan['correct_warp_predicate']):warps.setdefault(r['trial_id'],r['frame'])
        if match(r,plan['source_entry_predicate']):entries.setdefault(r['trial_id'],r['frame'])
    for r in rows(run/'results.csv'):assert r['target_frame']==targets.get(r['trial_id'],'')
    assert not targets and not warps and not entries
    valid=dict(world=3,level=1,mode=1,task=3,engine=8,area_type=2,pointer=47,entrance=0)
    screening=[];transitions=[];landing_rows=[]
    for trial in config['trials']:
        name=trial['id'];data=[r for r in trace if r['trial_id']==name]
        ground=next((r for r in data if int(r['frame'])>6855 and r['state']=='0' and r['y']=='112' and match(r,valid)),None)
        death=next((r for r in data if r['engine']=='11'),None)
        reset=next((r for r in data if r['side_timer']=='16'),None)
        stomps=[]
        for f in range(6845,6917):
            a,b=ram[name,f-1],ram[name,f]
            for slot in range(6):
                if a[0x1e+slot]==0 and b[0x1e+slot]==4:
                    assert a[0x16+slot]==b[0x16+slot]==6 and a[0x491+slot]==0 and b[0x491+slot]==1 and b[0x9f]==252
                    event=dict(trial_id=name,frame=f,slot=slot,enemy_id=6,enemy_x=b[0x6e+slot]*256+b[0x87+slot],enemy_y=b[0xcf+slot],
                        player_x=b[0x6d]*256+b[0x86]+b[0x400]/256,player_y=b[0xce],stomp_chain=b[0x484],enemy_state_before=0,enemy_state_after=4,player_vertical_speed_after=-4)
                    stomps.append(event);transitions.append(event)
        changed=name!='noop';useful=changed and ground is not None
        if useful:
            assert len(stomps)==1 and stomps[0]['slot']==1 and int(ground['frame']) in (6889,6890,6891)
            for f in range(6844,6907):
                assert all(ix[name,f][k]==ix['baseline',f][k] for k in ('xpage','x','xsub','speed','force','abs_speed','facing','moving','camera_page','camera_x','scroll'))
            assert ground['speed']=='40' and reset['frame']=='6916';landing_rows.append(ground)
        elif changed:assert name=='j6853-h1' and ground is None and death['frame']=='6873'
        screening.append(dict(trial_id=name,useful_early_ground=useful,first_normal_ground=int(ground['frame']) if ground else '',
            ground_x=x(ground) if ground else '',ground_y=int(ground['y']) if ground else '',ground_speed=int(ground['speed']) if ground else '',
            earlier_ground_frames=6900-int(ground['frame']) if ground else '',ground_force=int(ground['force']) if ground else '',ground_y_dummy=int(ground['y_dummy']) if ground else '',
            stomp_count=len(stomps),stomp_frames=';'.join(str(r['frame']) for r in stomps),stomp_slots=';'.join(str(r['slot']) for r in stomps),
            first_engine11=int(death['frame']) if death else '',first_side_reset=int(reset['frame']) if reset else '',source_entry='',correct_warp='',correct_8_1=''))
    assert len(landing_rows)==len(saved['movies'])==5 and rows(HERE/'evidence/landings.csv')==landing_rows
    for candidate in saved['movies']:
        name=candidate['trial_id'];raw=(ROOT/candidate['path']).read_bytes();assert raw==(run/'candidates'/f'{name}.fm2').read_bytes()
        assert hashlib.sha256(raw).hexdigest()==candidate['sha256']!=manifest['parent']['sha256']
    compact=[r for r in trace if r['trial_id']!='baseline' and (6844<=int(r['frame'])<=6857 or 6871<=int(r['frame'])<=6876 or 6887<=int(r['frame'])<=6893 or int(r['frame']) in (6867,6869,6900,6906,6907,6916,8000))]
    summary=dict(id='E042',arm='direct-hop',status='partial_gain',source_commit=commit,source_dirty=False,explicit_entries=7,unique_histories=7,changed_entries=6,
        explicit_controls=1,automatic_harness_controls=2,automatic_observer_controls=2,historical_trace_values=59007,noop_trace_values=59007,full_snapshots=584,
        prior_branch_ram_match=True,prior_full_snapshot_pairs=73,terminal_ram_pairs=8,target_frame_pairs=8,selected_candidates=saved['movies'],outcomes=screening,
        interpretation='Five retimings stomp only the middle Goomba and ground6889/6890/6891 with raw40 and identical horizontal position/force/camera through6906. This is a9–11-frame earlier grounded input window, not a section timing gain. j6853-h1 dies6873. All surviving inherited tails still drop6907/reset6916 and no correct source pipe/warp/8-1 is reached by8000.',
        qualification='Normal-ground scoring requires the correct playable room, not state0 during death/reload. Raw observer events for the dead candidate include a later7099 reset state, which is excluded here. Native evidence only for these recovery/hop histories; root verification is separate.',
        source_files_sha256={str(p.relative_to(ROOT)):sha(p) for p in (run/'run.json',obs/'observation.json',obs/'checkpoints.csv',obs/'geometry-ram.csv',obs/'terminal.csv',obs/'branch-ram.hex')})
    return {'evidence/summary.json':encode(summary),'evidence/screening.csv':csv_bytes(screening),'evidence/enemy-transitions.csv':csv_bytes(transitions),'evidence/selected-checkpoints.csv':csv_bytes(compact)}
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--write',action='store_true');a=p.parse_args()
    for name,raw in build().items():
        if a.write:(HERE/name).write_bytes(raw)
        else:assert (HERE/name).read_bytes()==raw,name
    print('E042 direct hop:7 histories,59007 historical values,584 snapshots,8 terminal/target pairs and5 useful early-ground movies checked; no gameplay.')
