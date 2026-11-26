#!/usr/bin/env python3
"""Rebuild or check compact E031 evidence; never runs gameplay inputs."""
import argparse, collections, csv, hashlib, importlib.util, io, json
from pathlib import Path
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
LOCAL=ROOT/'local/experiments/E031'

def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def csv_rows(p):return list(csv.DictReader(p.open()))
def csv_bytes(rows):
    s=io.StringIO();w=csv.DictWriter(s,fieldnames=list(rows[0]),lineterminator='\n');w.writeheader();w.writerows(rows);return s.getvalue().encode()
def xp(r):return r['xpage']*256+r['x']+r['xsub']/256
def cam(r):return r['camera_page']*256+r['camera_x']
def state(b):
    return dict(x=b[0x6d]*256+b[0x86]+b[0x400]/256, y=(b[0xb5]-1)*256+b[0xce],
                camera=b[0x71a]*256+b[0x71c],spring_control=b[0x70e],spring_timer=b[0x786],
                spring_force=b[0x6db],scroll=b[0x6ff],scroll_position=b[0x755],scroll_amount=b[0x775],
                state=b[0x1d],speed=b[0x57],engine=b[0xe])

def build():
    run=LOCAL/'spring-contact-001';obs=LOCAL/'spring-observed-001';verify=LOCAL/'fceux-spring-001'
    rm=json.loads((run/'run.json').read_text());om=json.loads((obs/'observation.json').read_text())
    plan=json.loads((HERE/'plan.json').read_text());config=json.loads((HERE/'spring-contact.json').read_text())
    selected=json.loads((HERE/'selected.json').read_text())
    assert rm['status']==om['status']=='complete' and rm['config']==config
    assert sha(HERE/'spring-contact.json')==plan['config_sha256']==rm['hashes_sha256']['config']
    assert sha(ROOT/plan['parent'])==plan['parent_sha256']==rm['hashes_sha256']['movie']
    assert sha(run/'run.json')==om['source_run_sha256']
    assert sha(HERE/'observe.py')==om['driver_sha256'] and sha(HERE/'observe.lua')==om['worker_sha256']
    assert sha(ROOT/'scripts/try_inputs.py')==rm['hashes_sha256']['driver']
    assert sha(ROOT/'scripts/try_inputs.lua')==rm['hashes_sha256']['worker']
    for name,digest in om['outputs_sha256'].items():assert sha(obs/name)==digest,name
    results={r['trial_id']:r for r in csv_rows(run/'results.csv')}
    terminal={r['trial_id']:bytes.fromhex(r['ram_hex']) for r in csv_rows(obs/'terminal.csv')}
    for name,b in terminal.items():assert hashlib.sha256(b).hexdigest()==results[name]['ram_sha256'],name
    rows=collections.defaultdict(list)
    for r in csv_rows(obs/'checkpoints.csv'):
        rows[r['trial_id']].append({k:int(v) for k,v in r.items() if k!='trial_id'})
    assert rows['baseline']==rows['inherited-noop']==rows['jump-11250-h4']
    assert all(len(rs)==2005 and rs[0]['frame']==11246 and rs[-1]['frame']==13250 for rs in rows.values())
    s=importlib.util.spec_from_file_location('h',ROOT/'scripts/try_inputs.py');h=importlib.util.module_from_spec(s);s.loader.exec_module(h)
    _,lines,indices,inputs=h.read_movie(ROOT/plan['parent']);h.validate_config(config,inputs)
    screening=[]
    for trial in config['trials']:
        name=trial['id'];digest=hashlib.sha256(h.edited_movie(lines,indices,trial)).hexdigest()
        assert digest==plan['candidate_sha256'][name]==sha(run/'candidates'/(name+'.fm2'))
        rs=rows[name];active=[r for r in rs if r['spring_control']]
        first=active[0]['frame'] if active else None
        end=first
        lookup={r['frame']:r for r in rs}
        if first is not None:
            while end+1 in lookup and lookup[end+1]['spring_control']:end+=1
        frozen=[(b['frame'],cam(b)-cam(a)) for a,b in zip(rs,rs[1:])
                if first is not None and first<b['frame']<=end+1 and a['spring_control'] and xp(a)==xp(b) and cam(b)>cam(a)]
        at=lookup[11420]
        screening.append(dict(id=name,sha256=digest,first_spring=first or '',first_release=end+1 if first is not None else '',
            frozen_x_scroll_frames=len(frozen),frozen_x_camera_pixels=sum(x[1] for x in frozen),
            spring_force_at_release=lookup[end+1]['spring_force'] if first is not None and end+1 in lookup else '',
            x_11420=xp(at),signed_y_11420=256*(at['yhigh']-1)+at['y'],camera_11420=cam(at),
            first_death_engine=next((r['frame'] for r in rs if r['engine'] in (6,11)),''),
            next_section_frame=results[name]['target_frame'],next_section_frames_saved=results[name]['target_frames_earlier']))
    assert len(screening)==44 and len({r['sha256'] for r in screening})==43
    assert sum(bool(r['first_spring']) for r in screening)==29
    assert sum(r['next_section_frame']=='13122' for r in screening)==4
    assert all(not r['next_section_frame'] for r in screening if r['first_spring'])
    native={int(r['frame']):bytes.fromhex(r['ram_hex']) for r in csv_rows(obs/'ram-window.csv') if r['trial_id']==selected['trial']}
    native[11245]=bytes.fromhex((obs/'branch-ram.hex').read_text().strip())
    vm=json.loads((verify/'validation.json').read_text());assert vm['status']=='complete' and vm['original_start'] and vm['new_input_trials']==0
    assert sha(HERE/selected['candidate'])==selected['sha256']==vm['hashes']['movie']
    assert vm['hashes']['worker']==sha(HERE/'verify.lua') and vm['hashes']['driver']==sha(HERE/'verify.py')
    for name,digest in vm['outputs'].items():assert sha(verify/name)==digest,name
    fceux={int(r['frame']):bytes.fromhex(r['ram_hex']) for r in csv_rows(verify/'trace.csv')}
    assert list(fceux)==list(range(11245,11421)) and all(b==native[f] for f,b in fceux.items())
    checkpoints=[dict(frame=f,**state(b)) for f,b in fceux.items() if 11254<=f<=11274 or f in (11245,11300,11420)]
    decisive=[];pending=None;returned={};scroll={}
    for row in csv_rows(verify/'hooks.csv'):
        f=int(row['frame']);b=bytes.fromhex(row['ram_hex'])
        if row['site']=='horizontal_entry':pending=(f,b[0x70e])
        if row['site']=='horizontal_return' and pending is not None:
            pf,control=pending;pending=None
            if control:
                assert f==pf and int(row['cpu_a'])==control
                returned[f]=control
                decisive.append(dict(frame=f,site=row['site'],cpu_a=int(row['cpu_a']),cpu_x=int(row['cpu_x']),**state(b)))
        if row['site']=='scroll_entry' and f in returned:
            assert b[0x6ff]==returned[f]
            scroll[f]=b[0x6ff]
            decisive.append(dict(frame=f,site=row['site'],cpu_a=int(row['cpu_a']),cpu_x=int(row['cpu_x']),**state(b)))
    assert len(returned)==len(scroll)==12 and set(returned.values())=={1,2,3,4}
    assert fceux[11257][0x70e]==1 and fceux[11269][0x70e]==0
    before,after=state(fceux[11257]),state(fceux[11269])
    assert before['x']==after['x']==693.0625 and after['camera']-before['camera']==18
    base={r['frame']:r for r in rows['baseline']}
    assert xp(base[11269])-xp(base[11257])==30 and cam(base[11269])-cam(base[11257])==30
    summary=dict(experiment='E031',status='no_gain',explicit_entries=44,distinct_movies=43,changed_movies=42,
                 parent_input_entries=2,spring_entries=29,changed_no_spring_ties=2,
                 automatic_harness_controls=2,unchanged_observer_entries=44,automatic_observer_controls=2,
                 original_start_fceux_replays=1,matched_full_ram_frames=176,matched_bytes_per_frame=2048,
                 measured_effect=dict(frozen_x=693.0625,first=11257,last=11269,stationary_frames=12,camera_gain=18,
                                      baseline_x_gain_same_frames=30,baseline_camera_gain_same_frames=30),
                 source_sha256=sha(ROOT/'external/smb1-disassembly/src/prg.asm'),
                 provenance=dict(harness=rm,observer=om,verification=vm),
                 refs_sha256={str(p.relative_to(ROOT)):sha(p) for p in [HERE/'plan.json',HERE/'selected.json',
                    run/'run.json',obs/'observation.json',verify/'validation.json',Path(__file__)]},
                 interpretation='Stationary-X camera movement confirmed; no earlier8-3. Frozen movement costs30px relative to R000, with only18px scrolling. No affordable route/loader payoff observed; conditional allocation unused.')
    return {'evidence/summary.json':(json.dumps(summary,indent=2)+'\n').encode(),
            'evidence/screening.csv':csv_bytes(screening),'evidence/checkpoints.csv':csv_bytes(checkpoints),
            'evidence/instruction.csv':csv_bytes(decisive)}

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--write',action='store_true');a=p.parse_args()
    for name,data in build().items():
        path=HERE/name
        if a.write:path.parent.mkdir(parents=True,exist_ok=True);path.write_bytes(data)
        else:assert path.read_bytes()==data,name
    print('E031:44 entries,29 spring contacts,176 full-RAM FCEUX frames and12 instruction-confirmed scroll returns; no section gain.')

if __name__=='__main__':main()
