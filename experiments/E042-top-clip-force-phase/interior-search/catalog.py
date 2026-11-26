#!/usr/bin/env python3
"""Rebuild/check the completed E042 interior evidence. Never invokes an emulator."""
import argparse
import collections
import csv
import hashlib
import importlib.util
import io
import json
import subprocess
from pathlib import Path

from common import HERE, ROOT, PARENT, PARENT_SHA, actions, movie_for_masks, rows, sha
import search

DEFINITION_COMMIT='e03e3db61fb3dc91e38906c3d5b2271fa3103c1a'
FAILED_COMMIT='b564fbab58ee38380d92de7f23a620ba43ee3282'
RUN=ROOT/'local/experiments/E042/interior-search-002'
FAILED=ROOT/'local/experiments/E042/interior-search-001'


def digest(raw):return hashlib.sha256(raw).hexdigest()
def json_bytes(value):return (json.dumps(value,indent=2)+'\n').encode()
def csv_bytes(data,fields=None):
    out=io.StringIO();w=csv.DictWriter(out,fieldnames=fields or list(data[0]),lineterminator='\n')
    w.writeheader();w.writerows(data);return out.getvalue().encode()
def historical(commit,name):
    return subprocess.check_output(['git','show',f'{commit}:{name}'],cwd=ROOT)


def build():
    rel=str(HERE.relative_to(ROOT))
    definition_raw=historical(DEFINITION_COMMIT,rel+'/definition.json')
    assert (HERE/'definition.json').read_bytes()==definition_raw
    pins=json.loads(definition_raw)['files_sha256'];assert len(pins)==25
    mutable={rel+'/README.md',rel+'/results.csv'}
    for name,expected in pins.items():
        current=ROOT/name
        if name in mutable:
            assert digest(historical(DEFINITION_COMMIT,name))==expected,name
        else:
            assert sha(current)==expected,name
    source=json.loads((HERE/'source-evidence.json').read_text())
    for name,expected in source['files_sha256'].items():assert sha(ROOT/name)==expected,name
    plan=json.loads((HERE/'plan.json').read_text())
    assert plan['actions']==actions() and (plan['branch'],plan['last'],plan['width'],plan['maximum_expansions'],plan['keep_final'])==(7065,7141,256,1245184,32)
    meta=json.loads((RUN/'search.json').read_text());failed=json.loads((FAILED/'search.json').read_text())
    assert meta['status']=='complete' and meta['source']==dict(commit=DEFINITION_COMMIT,dirty=True)
    assert meta['config']==plan and meta['hashes']['definition']==digest(definition_raw)
    failed_definition=historical(FAILED_COMMIT,rel+'/definition.json')
    assert failed['status']=='failed' and failed['source']==dict(commit=FAILED_COMMIT,dirty=True)
    assert failed['error']=='ValueError: Unsupported Lua job value'
    assert failed['hashes']['definition']==digest(failed_definition)
    assert failed['hashes']['driver']==digest(historical(FAILED_COMMIT,rel+'/search.py'))
    assert not any((FAILED/n).exists() for n in ('job.lua','run.log','complete.txt','layers.csv','candidates'))
    prior_failure=json.loads((HERE/'evidence/initialization-failure.json').read_text())
    assert prior_failure['manifest_sha256']==sha(FAILED/'search.json')
    assert prior_failure['adaptive_expansions']==0 and not prior_failure['emulator_invoked']
    for name,expected in meta['outputs_sha256'].items():assert sha(RUN/name)==expected,name
    paths=dict(movie=ROOT/PARENT,runner=ROOT/'external/nesl/build/nesl',
        rom=ROOT/'roms/Super Mario Bros. (Japan, USA).nes',worker=HERE/'search.lua',driver=HERE/'search.py',
        common=HERE/'common.py',exporter=HERE/'export_prefix.py',plan=HERE/'plan.json',definition=HERE/'definition.json',
        harness=ROOT/'scripts/try_inputs.py',toolchain=ROOT/'toolchain.json')
    assert set(paths)==set(meta['hashes'])
    for key,path in paths.items():assert sha(path)==meta['hashes'][key],key
    assert sha(ROOT/PARENT)==PARENT_SHA
    spec=importlib.util.spec_from_file_location('h',ROOT/'scripts/try_inputs.py');h=importlib.util.module_from_spec(spec);spec.loader.exec_module(h)
    _,lines,indices,inputs=h.read_movie(ROOT/PARENT)
    assert len(inputs)==17868 and not any(r[0] for r in inputs[7063:7141])
    prior=ROOT/source['parent_observation']
    parent={int(r['frame']):r for r in rows(prior/'checkpoints.csv') if r['trial_id']=='contact-a' and 7065<=int(r['frame'])<=7141}
    assert rows(HERE/'evidence/parent-controls.csv')==[parent[f] for f in range(7065,7142)]
    prior_ram={int(r['frame']):r['ram_hex'] for r in rows(prior/'geometry-ram.csv') if r['trial_id']=='contact-a' and 7065<=int(r['frame'])<=7110}
    assert len(parent)==77 and len(prior_ram)==46
    reference_rows=rows(HERE/'evidence/e017-reference.csv')
    actual_reference={int(r['frame']):r for r in rows(ROOT/source['e017_trace']) if r['trial_id']=='k0' and 7065<=int(r['frame'])<=7141}
    assert reference_rows==[actual_reference[f] for f in range(7065,7142)]
    def point(r):
        x=256*int(r['xpage'])+int(r['x'])+int(r['xsub'])/256
        camera=256*int(r['camera_page'])+int(r['camera_x'])
        return dict(x=x,camera=camera,separation=x-camera,y=int(r['y']),speed=int(r['speed']),state=int(r['state']))
    reference={f:point(r) for f,r in actual_reference.items()}
    job=search.make_job(plan,paths['rom'],RUN,inputs,prior_ram,parent,reference)
    assert (RUN/'job.lua').read_text()=='return '+search.lua_job_value(job,h)+'\n'
    assert sha(RUN/'job.lua')==meta['job_sha256']
    complete=list(map(int,(RUN/'complete.txt').read_text().splitlines()))
    assert complete==[1216576,1915,256,32,76]
    expected_counts=dict(adaptive_expansions=1216576,archived_event_prefixes=1915,final_states=256,
        exported_final_movies=32,original_parent_controls=2,control_frame_advances=152,
        prior_watch_values=3876,prior_full_ram_pairs=45,branch_full_ram_match=True,parent_repeat_frames=76,continuation_trials=0)
    assert all(meta[k]==v for k,v in expected_counts.items())
    layers=rows(RUN/'layers.csv');assert len(layers)==76
    previous_expanded=0;previous_retained=1
    for f,row in zip(range(7066,7142),layers):
        assert int(row['frame'])==f and int(row['protected_paths'])==1
        assert int(row['expanded'])-previous_expanded==64*previous_retained
        assert sum(map(int,row['phase_counts'].split(':')))==int(row['retained'])<=256
        previous_expanded=int(row['expanded']);previous_retained=int(row['retained'])
    assert previous_expanded==1216576 and previous_retained==256
    controls=rows(RUN/'controls.csv');assert len(controls)==77
    control_index={int(r['frame']):r for r in controls};assert set(control_index)==set(range(7065,7142))
    for f,c in control_index.items():
        b=bytes.fromhex(c['ram_hex']);assert len(b)==2048
        assert c['masks_hex']==bytes(r[1] for r in inputs[7065:f]).hex()
        if f in prior_ram:assert c['ram_hex']==prior_ram[f]
        assert all(b[address]==int(parent[f][name]) for name,address in plan['watches'].items())
    finals=rows(RUN/'finals.csv');events=rows(RUN/'events.csv')
    assert len(finals)==256 and len(events)==1915
    assert sum(int(r['selected']) for r in finals)==32
    assert len(list((RUN/'candidates').glob('*.fm2')))==32
    exported=[]
    for i,row in enumerate(finals,1):
        assert (int(row['final_id']),int(row['frame']),int(row['selected']))==(i,7141,int(i<=32))
        masks=bytes.fromhex(row['masks_hex']);b=bytes.fromhex(row['ram_hex'])
        assert len(masks)==76 and all(m in actions() for m in masks) and len(b)==2048
        assert float(row['x'])==b[0x6d]*256+b[0x86]+b[0x400]/256
        assert int(row['signed_speed'])==(b[0x57]-256 if b[0x57]>=128 else b[0x57])
        assert int(row['y'])==b[0xce] and int(row['state'])==b[0x1d]
        assert int(row['camera'])==b[0x71a]*256+b[0x71c]
        assert float(row['separation'])==float(row['x'])-int(row['camera'])
        if i<=32:
            name=f'final-{i:02d}.fm2';raw=movie_for_masks(h,lines,indices,7065,masks)
            assert (RUN/'candidates'/name).read_bytes()==raw
            assert digest(raw)==meta['candidates'][name]['sha256']==meta['exported_movie_sha256'][name]
            exported.append(dict(final_id=i,movie=name,sha256=digest(raw),x=row['x'],signed_speed=row['signed_speed'],
                y=row['y'],state=row['state'],camera=row['camera'],separation=row['separation'],
                ram_sha256=digest(b),masks_hex=row['masks_hex']))
    assert any(r['masks_hex']==control_index[7141]['masks_hex'] and r['ram_hex']==control_index[7141]['ram_hex'] for r in finals)
    grouped=collections.defaultdict(list);prefixes=set()
    for i,row in enumerate(events,1):
        assert int(row['event_id'])==i
        f=int(row['frame']);masks=bytes.fromhex(row['masks_hex'])
        assert 7065<f<=7141 and len(masks)==f-7065 and all(m in actions() for m in masks)
        assert masks not in prefixes;prefixes.add(masks)
        assert int(row['engine'])==8 and int(row['area_type'])==2 and int(row['yhigh'])==1
        assert row['reasons'] in ('exit','position_with_offset')
        assert int(row['integer_separation'])>=132
        if row['reasons']=='exit':assert float(row['x'])>=1184
        else:assert float(row['x'])>reference[f]['x']
        grouped[f,row['reasons']].append(row)
    assert {k:len(v) for k,v in grouped.items()}=={(7080,'position_with_offset'):1243,(7101,'exit'):32,(7102,'exit'):640}
    event_summary=[]
    for (f,reason),group in sorted(grouped.items()):
        entry=dict(frame=f,reason=reason,count=len(group))
        for field in ('x','signed_speed','y','camera','separation','e017_x_delta'):
            vals=[float(r[field]) for r in group];entry['min_'+field]=min(vals);entry['max_'+field]=max(vals)
        event_summary.append(entry)
    earliest=next(r for r in events if r['event_id']=='1244');baseline=control_index[7101]
    compared=[k for k in earliest if k not in ('event_id','reasons','masks_hex')]
    assert all(earliest[k]==baseline[k] for k in compared)
    assert earliest['masks_hex']!=baseline['masks_hex']
    parent_final=control_index[7141]
    assert max(float(r['x']) for r in finals)==max(float(r['x']) for r in finals if int(r['integer_separation'])>=132)==1235.5625
    assert finals[0]['final_id']=='1' and float(finals[0]['x'])==1235.5625
    assert all(r['strong']=='0' and float(r['x'])<reference[7141]['x'] for r in finals)
    selected=[]
    for label,row in [('best_and_max_x',finals[0]),('max_separation',max(finals,key=lambda r:float(r['separation']))),('protected_parent',parent_final)]:
        item=dict(label=label,final_id=row.get('final_id',''),frame=7141)
        for k in ('x','signed_speed','cached_speed','y','yspeed','state','camera','separation','side_timer'):item[k]=row[k]
        item.update(x_delta_parent=float(row['x'])-float(parent_final['x']),x_delta_e017=float(row['x'])-reference[7141]['x'],
            separation_delta_parent=float(row['separation'])-float(parent_final['separation']),
            ram_sha256=digest(bytes.fromhex(row['ram_hex'])),masks_hex=row['masks_hex'])
        selected.append(item)
    summary=dict(id='E042',arm='interior-search',status='no_gain',
        definition_commit=DEFINITION_COMMIT,definition_sha256=digest(definition_raw),historical_definition_pins=25,
        parent=dict(path=PARENT,sha256=PARENT_SHA),
        failed_initialization=dict(path=str(FAILED.relative_to(ROOT)),manifest_sha256=sha(FAILED/'search.json'),
            source=failed['source'],adaptive_expansions=0,emulator_invoked=False,error=failed['error']),
        completed_search=dict(path=str(RUN.relative_to(ROOT)),manifest_sha256=sha(RUN/'search.json'),source=meta['source'],
            job_sha256=sha(RUN/'job.lua'),outputs_sha256=meta['outputs_sha256'],hashes=meta['hashes']),
        counts=expected_counts,maximum_expansions=1245184,frames=[7066,7141],masks=64,width=256,
        events=dict(position_with_offset=1243,exit=672,block=0,tall=0,upper=0,source_pipe_entry=0),
        earliest_exit=dict(event_id=1244,frame=7101,x=1184,signed_speed=24,y=127,camera=1034,separation=150,
            logged_state_ties_parent=True,compared_fields=compared,different_controller_prefix=True,
            masks_hex=earliest['masks_hex'],full_ram_equivalence='Not claimed: event archive has diagnostics, not full RAM.',
            interpretation='Existing witness exit reproduced; not a new improvement.'),
        endpoint=dict(frame=7141,e017=reference[7141],max_x_all_and_offset_finals=1235.5625,
            best_final_id=1,x_behind_e017=68.3125,x_delta_parent=0.75,speed=-1,parent_speed=4,
            y=144,yspeed=2,parent_y=176,parent_grounded=True,separation=148.5625,parent_separation=149.8125,
            qualified_improvements=0,strong_states=0),
        retained_evidence='All1915 prefix events and256 finals remain local/recoverable.32 existing full movie exports are reconstructed exactly; compact exported masks are retained. No extra movie copied because no measured state qualifies for continuation.',
        conclusion='No surviving E017 lead or qualifying continuation in this single bounded beam. The+0.75px witness-relative final trades away speed and1.25px separation and remains68.3125px behind E017. No new emulation, continuation or FCEUX replay was performed for this catalog.',
        limits=['Full emulator states are restored, but dedup uses only2048-byte RAM as a heuristic.',
            'Width256,16 terrain/motion phases, acceleration/offset/global rankings, active-room eligibility and horizon7141 prune possible histories.',
            'Event archives are immediate-parent predicate entry transitions, not once-ever or exhaustive lineage coverage.',
            'Layer maxima can belong to different histories; they are not concatenated into a claimed trajectory.',
            'No global impossibility or optimality claim; inherited suffixes of exported movies were not played by this search.'])
    result=[dict(id='interior-search-001',status='failed_before_emulator_launch',adaptive_expansions=0,archived_prefixes=0,exported_finals=0,local_frames_saved='',correct_8_1='',full_finish=''),
            dict(id='interior-search-002',status='no_gain',adaptive_expansions=1216576,archived_prefixes=1915,exported_finals=32,local_frames_saved='',correct_8_1='',full_finish='')]
    return {'evidence/summary.json':json_bytes(summary),'evidence/event-summary.csv':csv_bytes(event_summary),
            'evidence/selected-states.csv':csv_bytes(selected),'evidence/exported-movies.csv':csv_bytes(exported),'results.csv':csv_bytes(result)}


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--write',action='store_true');a=p.parse_args()
    for name,raw in build().items():
        path=HERE/name
        if a.write:path.write_bytes(raw)
        else:assert path.read_bytes()==raw,name
    print('E042 interior catalog:failed001 preserved;1,216,576 branches,1,915 archives,256 finals,32 exact movies and controls checked; no gameplay.')


if __name__=='__main__':main()
