#!/usr/bin/env python3
"""Check E043 unchanged observations and regenerate compact timing evidence."""
import argparse,csv,hashlib,io,json,re
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[1]
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def rows(p):
    with p.open()as f:return list(csv.DictReader(f))
def encode(v):return(json.dumps(v,indent=2)+'\n').encode()
def csv_bytes(data):
    out=io.StringIO();w=csv.DictWriter(out,fieldnames=list(data[0]),lineterminator='\n');w.writeheader();w.writerows(data);return out.getvalue().encode()
def state(b):
    x=b[0x6d]*256+b[0x86]+b[0x400]/256;c=b[0x71a]*256+b[0x71c]
    return dict(x=x,camera=c,separation=x-c,y=b[0xce],yhigh=b[0xb5],engine=b[0xe],state=b[0x1d],facing=b[0x33],moving=b[0x45],speed=b[0x57],force=b[0x705],cached_speed=b[0x700],side_timer=b[0x785],collision=b[0x490],star_task=b[0x746],interval=b[0x77f],screen_timer=b[0x7a0],climb_timer=b[0x789],relative_x=b[0x3ad],clock=100*b[0x7f8]+10*b[0x7f9]+b[0x7fa])
def build():
    native=ROOT/'local/experiments/E043/r000-001';failed=ROOT/'local/experiments/E043/donor-001';donor=ROOT/'local/experiments/E043/fceux-donor-001'
    n=json.loads((native/'observation.json').read_text());f=json.loads((failed/'observation.json').read_text());d=json.loads((donor/'validation.json').read_text())
    assert n['status']=='complete' and f['status']=='failed' and d['status']=='complete'
    assert n['source']['commit']==f['source']['commit']=='9dd53076a5acb4e74acfcb5cd83c9a901f0c8c6d'
    assert not n['source']['dirty'] and not f['source']['dirty'] and not d['source']['dirty']
    assert n['full_state_repeat_passed'] and n['full_ram_pairs']==2604 and n['watched_fields']==121
    assert '4-1 control not reached' in (failed/'runner.log').read_text()
    assert sha(native/'job.lua')==n['job_sha256'] and sha(failed/'job.lua')==f['job_sha256']
    for manifest,directory,key in ((n,native,'outputs_sha256'),(d,donor,'outputs')):
        for name,digest in manifest[key].items():assert sha(directory/name)==digest,name
    for name in ('donor-001','r000-001'):
        directory=failed if name.startswith('donor')else native
        assert(HERE/'evidence/initial'/f'{name}.json').read_bytes()==(directory/'observation.json').read_bytes()
    definition=json.loads((HERE/'definition.json').read_text())
    assert definition==json.loads((HERE/'evidence/initial/definition.json').read_text())
    for name,digest in definition['files_sha256'].items():
        path=HERE/'evidence/initial/README.md' if name==str((HERE/'README.md').relative_to(ROOT))else ROOT/name
        assert sha(path)==digest,name
    assert d['original_start'] and d['new_input_trials']==0 and d['first']==1 and d['last']==13000
    for name,path in [('movie',HERE/'source/mars608-happylee-10180S.fm2'),('rom',ROOT/'roms/Super Mario Bros. (Japan, USA).nes'),('parser',HERE/'observe.py')]:assert sha(path)==d['hashes'][name]
    donor_ram={int(r['frame']):bytes.fromhex(r['ram_hex'])for r in rows(donor/'trace.csv')}
    base_ram={int(r['frame']):bytes.fromhex(r['ram_hex'])for r in rows(native/'ram.csv')}
    assert len(donor_ram)==13000 and len(base_ram)==2604 and all(len(b)==2048 for b in list(donor_ram.values())+list(base_ram.values()))
    expected={'donor':{'control_4_1':5136,'flag_contact':7585,'castle_walk_engine5':7646,'star2':7647,'star3':7946,'star4':7978,'control_4_2':8642},'r000':{'control_4_1':3981,'flag_contact':5424,'castle_walk_engine5':5424,'star2':5550,'star3':5891,'star4':5923,'control_4_2':6584}}
    events=[];timing={}
    for name,data in [('donor',donor_ram),('r000',base_ram)]:
        first=expected[name]['control_4_1'];last=expected[name]['control_4_2']
        section={frame:b for frame,b in data.items()if first<=frame<=last}
        actual={'control_4_1':first,'control_4_2':last}
        for label,predicate in [('flag_contact',lambda b:b[0xe]in(4,5)),('castle_walk_engine5',lambda b:b[0xe]==5),('star2',lambda b:b[0x746]==2),('star3',lambda b:b[0x746]==3),('star4',lambda b:b[0x746]==4)]:
            actual[label]=next(frame for frame,b in section.items()if predicate(b))
        assert actual==expected[name]
        assert section[first][0x75f]==3 and section[first][0x75c]==0 and section[first][0xe]==8
        assert section[last][0x75f]==3 and section[last][0x75c]==1 and section[last][0xe]==8 and section[last][0x750]==65 and section[last][0x74e]==2
        for label,frame in actual.items():events.append(dict(parent=name,event=label,frame=frame,elapsed_from_control=frame-first,**state(data[frame])))
        timing[name]=dict(events=actual,entry_to_flag=actual['flag_contact']-first,flag_to_star2=actual['star2']-actual['flag_contact'],star2_to_star3=actual['star3']-actual['star2'],star3_to_star4=actual['star4']-actual['star3'],section_duration=last-first)
    hooks=[]
    for row in rows(donor/'hooks.csv'):
        if row['frame']=='7647':hooks.append(dict(frame=7647,site=row['site'],cpu_a=int(row['cpu_a']),cpu_x=int(row['cpu_x']),cpu_y=int(row['cpu_y']),**state(bytes.fromhex(row['ram_hex']))))
    selected={r['site']:r for r in hooks}
    assert selected['switch_before']['x']==3593.5 and selected['switch_after']['x']==3607.5
    assert selected['offscreen_bits']['cpu_a']==255 and selected['clamp_after']['x']==3351.5
    assert selected['impede_after']['x']==3350.5 and selected['impede_after']['collision']==254
    assert state(donor_ram[7647])['star_task']==2
    prefix=ROOT/'local/experiments/E043/donor-prefix-001';adapter=ROOT/'local/experiments/E043/donor-adapter-001'
    pm=json.loads((prefix/'observation.json').read_text());am=json.loads((adapter/'observation.json').read_text())
    assert pm['status']=='complete' and am['status']=='failed'
    for definition_name in ('prefix-definition.json','adapter-definition.json'):
        for path,digest in json.loads((HERE/definition_name).read_text())['files_sha256'].items():assert sha(ROOT/path)==digest,path
    for path,digest in pm['outputs_sha256'].items():assert sha(prefix/path)==digest,path
    assert pm['job_sha256']==am['job_sha256']==f['job_sha256']
    assert am['canonical_trace_sha256']==sha(donor/'trace.csv') and am['canonical_validation_sha256']==sha(donor/'validation.json')
    pr={int(r['frame']):r for r in rows(prefix/'trace.csv')}
    pn={int(r['frame']):bytes.fromhex(r['ram_hex'])for r in rows(prefix/'startup-ram.csv')}
    assert len(pr)==13001 and len(pn)==262 and all(len(b)==2048 for b in pn.values())
    watch_source=(HERE/'observe.lua').read_text().split('for i=0,5')[0]
    watches={name:int(addr,16)for name,addr in re.findall(r"\{'([^']+)',(0x[0-9a-f]+)\}",watch_source)}
    for i in range(6):
        for name,addr in [('enemy_flag',0xf),('enemy_id',0x16),('enemy_state',0x1e),('enemy_page',0x6e),('enemy_x',0x87),('enemy_y',0xcf),('enemy_yhigh',0xb6),('enemy_speed',0x58),('enemy_direction',0x46)]:watches[name+str(i)]=addr+i
    assert len(watches)==121
    for frame,b in pn.items():assert all(int(pr[frame][key])==b[address]for key,address in watches.items())
    first_ram=next(frame for frame in range(1,261)if pn[frame]!=donor_ram[frame])
    first_watch=next(frame for frame in range(1,261)if any(int(pr[frame][key])!=donor_ram[frame][address]for key,address in watches.items()))
    assert first_ram==first_watch==3
    assert all(pn[frame]==donor_ram[frame+1]for frame in range(1,41))
    assert int(pr[42]['interval'])==6 and donor_ram[42][0x77f]==7
    def game_control(b):return b[0x770]==1 and b[0x772]==3 and b[0xe]==8 and b[0x75f]==b[0x75c]==0
    assert next(frame for frame,b in sorted(pn.items())if game_control(b))==216
    assert next(frame for frame,b in donor_ram.items()if game_control(b))==196
    mismatch=dict(line.split('=',1)for line in(adapter/'mismatch.txt').read_text().splitlines())
    assert mismatch['frame']=='43' and 'inputframe 43' in(adapter/'runner.log').read_text()
    actual=bytes.fromhex(mismatch['actual']);expected_ram=bytes.fromhex(mismatch['expected']);assert expected_ram==donor_ram[43]
    delta=[dict(address=f'0x{i:04x}',native=actual[i],fceux=expected_ram[i])for i in range(2048)if actual[i]!=expected_ram[i]]
    assert delta==[dict(address='0x022c',native=0,fceux=248),dict(address='0x0230',native=0,fceux=248)]
    assert all(actual[address]==expected_ram[address]for address in watches.values())
    diagnosis=dict(prefix_source=pm['source'],adapter_source=am['source'],prefix_frames=13000,full_startup_snapshots=261,terminal_full_snapshots=1,compared_same_frame_startup_ram=260,compared_same_frame_watch_values=260*121,first_full_ram_difference=3,first_watched_difference=3,unadapted_native_frames1_to40_equal_fceux_frames2_to41=True,start42_interval_native=6,start42_interval_fceux=7,first_normal_game_control_native=216,first_normal_game_control_fceux=196,
        source_explanation='Unadapted loadrom has no power-on deadframe; native startup is one frame ahead through the pre-Start prefix. The same Start42 lands on a different interval phase; screen timer initialization misses a decrement and normal control is20frames later. This diagnoses unadapted playback, not a controller failure.',
        adapter_result='Existing pre-row1 poweron matched all2048bytes for42frames, then stopped at the first strict gate mismatch43. No continued section or restored repeat occurred; no adaptive correction or relaxed gate.',adapter_first_mismatch_frame=43,adapter_first_mismatch_bytes=delta,adapter_watched_fields_equal_at_failure=True,
        qualification='Native donor compatibility remains unverified. Canonical original-start FCEUX provides the donor mechanism evidence. Dirty source flags are preserved; the exact runtime/input/dependency pins passed for both diagnostics.',
        source_files_sha256={str(q.relative_to(ROOT)):sha(q)for q in(prefix/'observation.json',prefix/'trace.csv',prefix/'startup-ram.csv',adapter/'observation.json',adapter/'runner.log',adapter/'mismatch.txt')})
    summary=dict(id='E043',stage='unchanged source observation',changed_input_histories=0,external_donor_movies=1,unchanged_benchmark_movies=1,native_original_start_attempts=4,native_completed_section_observations=1,native_completed_restored_repeats=1,native_failed_branch_matches=1,native_completed_prefix_diagnostics=1,native_failed_startup_adapters=1,canonical_fceux_original_start_observations=1,
        native_r000={'source':n['source'],'branch_frame':3981,'target_frame':6584,'watched_fields':121,'trace_pairs':2604,'full_ram_pairs':2604},
        native_donor_failure={'source':f['source'],'end_frame_bound':13000,'reason':'No matching4-1control; no donor native timing claim.'},
        donor_fceux={'source':d['source'],'full_ram_frames':13000,'movie_sha256':d['hashes']['movie'],'emulator_sha256':d['hashes']['emulator'],'settings':d['settings']},timing=timing,
        observed_mechanism='Donor grabs the flag at separation242.5, then its rightward climbing switch adds14. The offscreen mask becomes255, the left clamp moves Mario to cameraX3351.5, and the hooked collision ejects to3350.5 with collisionbit0clear. StarFlagTask reaches2 on that same7647 frame.',
        qualification='Different-category unchanged source observation. Setup/clock/countdown differ fromR000; these timing spans are not transferable savings. No edited history, frame-rule improvement, calibrated full-run result, or promoted record.',
        source_files_sha256={str(q.relative_to(ROOT)):sha(q)for q in (native/'observation.json',failed/'observation.json',failed/'runner.log',donor/'validation.json',donor/'trace.csv',donor/'hooks.csv')})
    return {'evidence/observation-summary.json':encode(summary),'evidence/timing-events.csv':csv_bytes(events),'evidence/wrap-hook-summary.csv':csv_bytes(hooks),'evidence/native-diagnosis.json':encode(diagnosis)}
if __name__=='__main__':
    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('--write',action='store_true');a=ap.parse_args()
    for name,raw in build().items():
        if a.write:(HERE/name).write_bytes(raw)
        else:assert(HERE/name).read_bytes()==raw,name
    print('E043 unchanged source observation: native controls, canonical donor, timingevents and executed wrap chain checked; no gameplay.')
