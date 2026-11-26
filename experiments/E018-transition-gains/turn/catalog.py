#!/usr/bin/env python3
"""Rebuild compact E018 turn evidence without invoking an emulator."""
import csv
import hashlib
import importlib.util
import json
from collections import Counter
from pathlib import Path
from generate import ARM, ROOT, SEED, SEED_SHA256, stage_a

LOCAL = ROOT / 'local/experiments/E018'
RUNS = ['stage-a','stage-b-early-r','stage-b-early-lr','stage-b-late-r']
SELECTIONS = {
 'stage-a':['baseline','control-la16514-h2-no-prep','p16513-R-h1','p16513-LR-h1','p16514-R-h1'],
 'stage-b-early-r':['early-r-b1-R-h6'],
 'stage-b-late-r':['late-r-b4-R-h16'],
}


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def rows(path):
    with path.open(newline='') as file:
        return list(csv.DictReader(file))


def writecsv(name, data):
    with (ARM/name).open('w',newline='') as file:
        writer=csv.DictWriter(file,fieldnames=list(data[0]),lineterminator='\n')
        writer.writeheader();writer.writerows(data)


def signed(value):
    n=int(value);return n-256 if n>127 else n


def eligible(summary,state):
    if not state or not summary['trial_id'].startswith('p'):
        return False
    ground=int(summary['first_landing'])
    return (ground<=16535 and state['engine']=='8' and state['state']=='0' and
            state['y']=='128' and state['yhigh']=='1' and signed(state['speed'])<=-24 and
            int(state['camera_page'])*256+int(state['camera_x'])==3345 and
            state['area_pointer']=='2' and state['entrance_page']=='0' and
            state['collision']=='255' and state['side_timer']=='0' and
            (not summary['death'] or int(summary['death'])>ground) and
            (not summary['first_side_collision'] or int(summary['first_side_collision'])>ground))


def main():
    spec=importlib.util.spec_from_file_location('turn_return',ARM/'return.py')
    ret=importlib.util.module_from_spec(spec);spec.loader.exec_module(ret)
    expected={'stage-a':stage_a()}
    expected.update({'stage-b-'+name:ret.generate(name) for name in ['early-r','early-lr','late-r']})
    entries=[];selected=[];runs=[];hashes=set();qualified=0;gate_rows=[]
    for name in RUNS:
        run=LOCAL/('turn-'+name+'-001');obs=LOCAL/('turn-'+name+'-observed-001')
        meta=json.loads((run/'run.json').read_text());observed=json.loads((obs/'observation.json').read_text())
        assert meta['status']=='complete' and meta['config']==expected[name]
        assert (obs/'complete.txt').read_text()=='ok\n'
        assert meta['hashes_sha256']['driver']==sha(ROOT/'scripts/try_inputs.py')
        assert meta['hashes_sha256']['worker']==sha(ROOT/'scripts/try_inputs.lua')
        assert meta['hashes_sha256']['movie']==sha(Path(meta['movie']))
        assert observed['job_sha256']==sha(run/'job.lua')
        for file,identity in observed['outputs_sha256'].items():
            assert sha(obs/file)==identity
        scores={r['trial_id']:r for r in rows(run/'results.csv')}
        summaries={r['trial_id']:r for r in rows(obs/'summary.csv')}
        checkpoints=rows(obs/'checkpoints.csv');states={(r['trial_id'],r['frame']):r for r in checkpoints}
        assert scores['noop']['ram_sha256']==scores['baseline']['ram_sha256']
        assert scores['noop']['target_frame']==scores['baseline']['target_frame']
        for trial in meta['config']['trials']:
            ident=trial['id'];score=scores[ident];summary=summaries[ident]
            movie=run/score['candidate_path'];identity=sha(movie)
            assert identity==meta['candidate_sha256'][movie.name];hashes.add(identity)
            assert score['target_frame']==summary['water_ready']
            landing=states.get((ident,summary['first_landing']))
            gate=eligible(summary,landing) if name=='stage-a' else ''
            prequalified=postqualified=''
            hop=next((e['frame'] for e in trial['edits'] if e['buttons'][7]=='A'),None)
            if name.startswith('stage-b') and ident!='noop':
                before=states[(ident,str(hop-1))];after=states[(ident,str(hop))]
                prequalified=(before['engine']=='8' and before['state']=='0' and int(before['absolute'])>=25)
                postqualified=(after['engine']=='8' and after['state']=='1' and after['max_right']=='40' and int(after['friction_hi'])*256+int(after['friction_lo'])==456)
                qualified+=bool(prequalified and postqualified)
            if gate:
                gate_rows.append(dict(trial_id=ident,landing=int(summary['first_landing']),
                                      x=int(landing['xpage'])*256+int(landing['x'])+int(landing['xsub'])/256,
                                      speed=signed(landing['speed']),force=int(landing['force']),
                                      facing=int(landing['facing']),moving=int(landing['moving']),
                                      running_speed=int(landing['running_speed']),running_timer=int(landing['running_timer']),
                                      candidate_sha256=identity))
            entries.append(dict(batch=name,trial_id=ident,water_ready=score['target_frame'],
                                water_frames_earlier_than_R000=(16719-int(score['target_frame'])) if score['target_frame'] else '',
                                first_air=summary['first_air'],first_normal_landing=summary['first_landing'],
                                stage_b_eligible=gate,prejump_qualified=prequalified,jump_qualified=postqualified,
                                first_side_collision=summary['first_side_collision'],pipe_entry=summary['pipe_entry'],
                                death=summary['death'],below=summary['below'],first_fast_walk=summary['first_fast_walk'],
                                first_fast_run=summary['first_fast_run'],final_x=summary['final_x'],
                                final_y=summary['final_y'],final_engine=summary['final_engine'],
                                ram_sha256=score['ram_sha256'],movie_sha256=identity))
        for row in checkpoints:
            f=int(row['frame'])
            if row['trial_id'] in SELECTIONS.get(name,[]) and (f<=16551 or f in [16555,16560,16565,16569,16570,16719,16728,16740,16850]):
                selected.append(dict(batch=name,**row))
        explicit=[r for r in entries if r['batch']==name]
        runs.append(dict(batch=name,explicit_entries=len(meta['config']['trials']),
                         local_run=str(run.relative_to(ROOT)),observer_run=str(obs.relative_to(ROOT)),
                         target_frames=dict(Counter(r['water_ready'] or 'not_reached' for r in explicit)),
                         source=meta['source'],hashes_sha256=meta['hashes_sha256'],
                         run_sha256=sha(run/'run.json'),results_sha256=sha(run/'results.csv'),
                         job_sha256=sha(run/'job.lua'),observer=observed))
    assert len(entries)==174 and len(gate_rows)==4
    assert qualified==144
    assert all(not r['death'] for r in entries)
    assert [r['water_ready'] for r in entries if r['water_ready']]==['16728','16740','16740']
    writecsv('screening.csv',entries)
    writecsv('selected-checkpoints.csv',selected)
    writecsv('eligible-landings.csv',gate_rows)
    retained={p.name:sha(p) for p in sorted((ARM/'candidates').glob('*.fm2'))}
    summary=dict(status='bounded negative for room timing; confirmed latent acceleration-state mechanism',
                 plan_commit='8388a937291765cef97c63e0c066e1fc19a29944',
                 conditional_commit='3022450d9fa46449c8300bfc50b419f4b826b424',
                 explicit_entries=174,distinct_exported_movie_hashes=len(hashes),harness_runs=4,
                 explicit_noops=4,other_explicit_controls=2,automatic_baselines=4,
                 observer_replays=dict(completed_jobs=4,new_input_variants=0),
                 stage_a_eligible_landings=4,stage_b_seeds=3,qualified_second_jumps=qualified,
                 completed_changed_water_entries=2,best_changed_pipe_entry=16570,best_changed_water_ready=16740,
                 reference_water_ready=16719,parent_water_ready=16728,changed_gain_vs_reference=-21,
                 full_run_gain=None,full_run_note='No full finish measured in this arm; no full-run failure claimed.',
                 seed=dict(movie=str(SEED.relative_to(ROOT)),sha256=SEED_SHA256),
                 retained=retained,runs=runs,
                 compact_outputs_sha256={p.name:sha(p) for p in sorted(ARM.glob('*.csv'))},
                 note='first_normal_landing requires engine8: a pipe landing that immediately switches to engine3 is separately recorded at pipe_entry. All trial bounds and horizons remain explicit; absence of death alone is not success.')
    (ARM/'run-summary.json').write_text(json.dumps(summary,indent=2)+'\n')
    print(json.dumps({k:summary[k]for k in ['explicit_entries','distinct_exported_movie_hashes','harness_runs','qualified_second_jumps','best_changed_water_ready','changed_gain_vs_reference']},indent=2))


if __name__=='__main__':
    main()
