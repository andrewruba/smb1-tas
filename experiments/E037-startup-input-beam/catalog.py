#!/usr/bin/env python3
"""Summarize/check completed E037 artifacts without emulation or new trials."""
import argparse
import csv
import hashlib
import io
import json
import re
from collections import defaultdict
from pathlib import Path

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[1]
LOCAL=ROOT/'local/experiments/E037'


def sha(path): return hashlib.sha256(path.read_bytes()).hexdigest()
def read(path): return json.loads(path.read_text())
def rows(path):
    with path.open() as stream: return list(csv.DictReader(stream))
def blob(value): return (json.dumps(value,indent=2)+'\n').encode()
def csv_blob(values):
    out=io.StringIO(newline='')
    writer=csv.DictWriter(out,fieldnames=list(values[0]),lineterminator='\n')
    writer.writeheader();writer.writerows(values)
    return out.getvalue().encode()
def x(row): return row['xpage']*256+row['x']+row['xsub']/256


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--write',action='store_true');args=parser.parse_args()
    beam_path=LOCAL/'startups-001'
    beam=read(beam_path/'search.json');definition=read(HERE/'definition.json')
    continuation=read(HERE/'continuation-plan.json');plan=read(HERE/'plan.json')
    assert beam['status']=='complete' and beam['adaptive_expansions']==473152
    assert beam['source']['commit'].startswith('24d649d') and not beam['source']['dirty']
    assert beam['config']==plan
    for name,digest in definition['files_sha256'].items(): assert sha(ROOT/name)==digest,name
    assert sha(beam_path/'search.json')==continuation['source_run_sha256']
    assert sha(ROOT/plan['parent'])==plan['parent_sha256']==continuation['parent_sha256']
    artifacts={}; beam_summary=[]; peaks=[]; continuation_summary=[]; selected=[]
    trajectories={}
    fields=['world','level','mode','task','engine','state','xpage','x','xsub','speed','force',
            'facing','moving','friction_hi','friction_lo','abs_speed','running_speed','running_timer',
            'y','yhigh','yspeed','player_y_fraction','camera_page','camera_x','pointer','entrance','saved_pad']
    for part,branch,endpoint,peak,fall,count,useful_count in [
            ('first',15223,15305,15256,15259,328736,1178),
            ('final',17589,17626,17614,17617,144416,256)]:
        result=next(r for r in beam['windows'] if r['id']==part)
        directory=beam_path/part
        assert result['status']=='complete' and result['adaptive_expansions']==count
        for name,digest in result['outputs_sha256'].items(): assert sha(directory/name)==digest
        assert sha(directory/'job.lua')==result['job_sha256']
        for name,digest in result['candidate_sha256'].items(): assert sha(directory/'candidates'/name)==digest
        layers=rows(directory/'layers.csv');useful=rows(directory/'useful.csv');events=rows(directory/'events.csv')
        assert len(layers)==endpoint-branch and len(useful)==useful_count and not events
        assert all(r['baseline_protected']=='1' and int(r['retained'])<=128 for r in layers)
        assert max(float(r['best_generated_delta']) for r in layers)==0.125
        assert float(layers[-1]['best_generated_delta'])==float(layers[-1]['best_score_delta'])==0
        positive=[r for r in layers if float(r['best_generated_delta'])>0]
        assert [int(r['frame']) for r in positive]==list(range(peak-1,peak+3))
        paths=rows(directory/'paths.csv')
        assert not any(t['masks_hex'].startswith(p['masks_hex']) for t in paths if t['kind']=='final'
                       for p in useful if float(p['x_delta'])>0)
        peaks.extend(dict(window=part,**r) for r in paths
                     if r['kind']=='layer_x' and peak-1<=int(r['frame'])<=peak+2)
        beam_summary.append(dict(window=part,expansions=count,baseline_x=result['baseline_x'],
                                 terminal_x=result['best_retained_x'],max_frontier_lead=0.125,
                                 useful_prefixes=useful_count,ineligible_leads=0))
        artifacts[f'{part}-layers.csv']=(directory/'layers.csv').read_bytes()

        run_dir=LOCAL/f'continue-{part}-001';obs_dir=LOCAL/f'observed-{part}-001'
        run=read(run_dir/'run.json');obs=read(obs_dir/'observation.json')
        selection=next(s for s in continuation['selections'] if s['window']==part)
        assert run['status']==obs['status']=='complete'
        assert run['source']['commit'].startswith('f081879')
        assert run['hashes_sha256']['config']==selection['config_sha256']==sha(HERE/f'continue-{part}.json')
        assert run['hashes_sha256']['movie']==plan['parent_sha256']
        for label,path in [('driver',ROOT/'scripts/try_inputs.py'),('worker',ROOT/'scripts/try_inputs.lua'),
                           ('rom',ROOT/run['rom']),('runner',ROOT/run['runner'])]:
            assert sha(path)==run['hashes_sha256'][label]
        assert (run_dir/'complete.txt').read_text()==(obs_dir/'complete.txt').read_text()=='ok\n'
        assert obs['source_run_sha256']==sha(run_dir/'run.json')
        assert obs['job_sha256']==sha(run_dir/'job.lua')
        for label,path in [('driver',ROOT/'experiments/E028-transition-discovery/observe.py'),
                           ('worker',ROOT/'experiments/E028-transition-discovery/observe.lua'),
                           ('runner',ROOT/run['runner'])]: assert sha(path)==obs[label+'_sha256']
        for name,digest in obs['outputs_sha256'].items(): assert sha(obs_dir/name)==digest
        for name,digest in run['candidate_sha256'].items(): assert sha(run_dir/'candidates'/name)==digest
        assert sha(HERE/'candidates'/f'{part}-peak.fm2')==selection['movie_sha256']
        assert sha(run_dir/'candidates'/f'{part}-peak.fm2')==selection['movie_sha256']
        scores={r['trial_id']:r for r in rows(run_dir/'results.csv')}
        assert scores['baseline']['target_frame']==scores['inherited-noop']['target_frame']=='17867'
        assert scores[part+'-peak']['target_frame']==''
        ts=defaultdict(dict)
        for row in rows(obs_dir/'checkpoints.csv'):
            name=row.pop('trial_id');parsed={k:int(v) for k,v in row.items()};ts[name][parsed['frame']]=parsed
        assert ts['baseline']==ts['inherited-noop']
        assert set(ts)=={'baseline','inherited-noop',part+'-peak'}
        assert all(set(t)==set(range(branch+1,17951)) for t in ts.values())
        baseline=ts['baseline'];candidate=ts[part+'-peak'];trajectories[part]=ts
        assert x(candidate[peak])-x(baseline[peak])==0.125
        assert next(f for f in range(peak+1,endpoint+1) if x(candidate[f])<x(baseline[f]))==fall
        assert all(r['engine']==8 for r in candidate.values())
        room={'world':7,'level':3,'mode':1,'task':3,'engine':8,'area_type':3,'pointer':229,'entrance':7,'xpage':7}
        room_base=next((f for f,r in baseline.items() if all(r[k]==v for k,v in room.items())),None)
        room_candidate=next((f for f,r in candidate.items() if all(r[k]==v for k,v in room.items())),None)
        if part=='first': assert room_base==15917 and room_candidate is None
        measured=dict(window=part,first_negative_delta_frame=fall,peak_frame=peak,peak_x_delta=0.125,
                      endpoint=endpoint,endpoint_x_delta=x(candidate[endpoint])-x(baseline[endpoint]),
                      baseline_second_room=room_base,candidate_second_room=room_candidate,
                      baseline_internal_axe=17867,candidate_internal_axe=None,horizon=17950,
                      candidate_engine_eight_entire_horizon=True,
                      source_run_sha256=sha(run_dir/'run.json'),observation=obs,
                      selected_movie_sha256=selection['movie_sha256'],results=scores)
        continuation_summary.append(measured)
        chosen_frames=list(range(branch+1,endpoint+1))+[15740,15746,15747,15917,17626,17867,17868,17950]
        for name in ('baseline',part+'-peak'):
            for frame in sorted({f for f in chosen_frames if f>branch}):
                row=ts[name][frame]
                selected.append(dict(window=part,trial_id=name,frame=frame,absolute_x=x(row),
                                     x_delta=x(row)-x(baseline[frame]),**{k:row[k] for k in fields}))

    fdir=LOCAL/'fceux-final-001';validation=read(fdir/'validation.json');toolchain=read(ROOT/'toolchain.json')
    assert validation['status']=='complete' and validation['original_start']
    assert (validation['first'],validation['last'])==(17589,17626)
    assert validation['settings']=={'PAL':0,'NewPPU':0}
    for name,digest in validation['outputs'].items(): assert sha(fdir/name)==digest
    for label,path in [('movie',HERE/'candidates/final-peak.fm2'),('driver',HERE/'verify.py'),
                       ('worker',HERE/'verify.lua'),('game_source',ROOT/'external/smb1-disassembly/src/prg.asm')]:
        assert sha(path)==validation['hashes'][label]
    assert validation['hashes']['rom']==toolchain['baseline']['rom_file_sha256']
    assert validation['hashes']['emulator']==toolchain['fceux']['binary_sha256']
    source=(ROOT/'experiments/E028-transition-discovery/observe.lua').read_text()
    watches={k:int(v,16) for k,v in re.findall(r"\{'([^']+)',0x([a-f0-9]+)\}",source)}
    for prefix in ('whirlpool_page','whirlpool_left','whirlpool_length'):
        address=watches.pop(prefix)
        for index in range(5): watches[prefix+str(index)]=address+index
    assert len(watches)==72
    frows=rows(fdir/'trace.csv');assert [int(r['frame']) for r in frows]==list(range(17589,17627))
    old_path=ROOT/'local/experiments/E035/fceux-ground-001/trace.csv'
    old_branch=next(r for r in rows(old_path) if r['frame']=='17589')
    assert frows[0]['ram_hex']==old_branch['ram_hex'] and len(bytes.fromhex(old_branch['ram_hex']))==2048
    compared=[]
    for row in frows[1:]:
        frame=int(row['frame']);memory=bytes.fromhex(row['ram_hex']);values={k:memory[a] for k,a in watches.items()}
        assert all(v==trajectories['final']['final-peak'][frame][k] for k,v in values.items()),frame
        compared.append(dict(frame=frame,**values))
    artifacts.update({'beam-run.json':blob(beam),'beam-summary.csv':csv_blob(beam_summary),
                      'frontier-peaks.csv':csv_blob(peaks),'continuation.json':blob(continuation_summary),
                      'checkpoints.csv':csv_blob(selected),'fceux-trace.csv':csv_blob(compared),
                      'fceux-validation.json':blob(validation),
                      'branch-comparison.json':blob(dict(frame=17589,bytes=2048,mismatches=0,
                          ram_sha256=hashlib.sha256(bytes.fromhex(old_branch['ram_hex'])).hexdigest(),
                          reference=str(old_path.relative_to(ROOT)),reference_sha256=sha(old_path),
                          scope='Full branch RAM agrees with prior original-start FCEUX control prefix; native watched-field comparison begins 17590.'))})
    summary=dict(status='no_gain',adaptive_expansions=473152,beam_windows=2,beam_automatic_controls=4,
                 explicit_continuation_entries=4,changed_continuation_movies=2,
                 continuation_automatic_controls=4,exact_history_reobservations=4,observer_automatic_controls=4,
                 conditional_repair_entries=0,original_start_fceux_replays=1,
                 frontier_peak=0.125,first_actual_lead_lost=15259,final_actual_lead_lost=17617,
                 new_internal_axe_by_17950=False,first_peak_correct_second_room_by_17950=False,
                 fceux=dict(branch_bytes=2048,branch_mismatches=0,first_compared_frame=17590,last_compared_frame=17626,
                            frames=37,watched_fields=72,compared_values=2664,mismatches=0),
                 outputs_sha256={name:hashlib.sha256(data).hexdigest() for name,data in artifacts.items()},
                 scope='Bounded heuristic beams and two fixed inherited continuations. Frontier envelopes are not individual trajectories. No optimality or calibrated full-run gain claimed.')
    artifacts['summary.json']=blob(summary)
    destination=HERE/'evidence'
    if args.write:
        destination.mkdir(exist_ok=True)
        for name,data in artifacts.items(): (destination/name).write_bytes(data)
    else:
        for name,data in artifacts.items(): assert (destination/name).read_bytes()==data,name
    print('E037: 473152 expansions, four fixed continuation entries, no surviving lead; FCEUX branch and 2664 native values agree.')


if __name__=='__main__':main()
