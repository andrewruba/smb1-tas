#!/usr/bin/env python3
"""Check/catalog root's completed arrival and height trials; no emulator calls."""
import argparse
from collections import defaultdict
import csv
import hashlib
import io
import json
from pathlib import Path

ROOT=Path(__file__).resolve().parents[3]
HERE=Path(__file__).resolve().parent
LOCAL=ROOT/'local/experiments/E020'
FAMILIES={'arrival':6,'height':35}
SELECTIONS=[('approach-left-8','arrival','left-8'),
            ('durable-145','height','teleport-u000'),
            ('higher-placement','height','teleport-u016'),
            ('normal-switch','height','normal-u000')]
CHECKPOINTS={
    ('arrival','left-8'):{7886,7889,7890,7891,7893,7894,7895,8080},
    ('height','teleport-u000'):{7895,7896,7897,7913,7914,7915,8000,8250},
    ('height','teleport-u008'):{7902,7903,7904,7923,7924,8250},
    ('height','teleport-u016'):{7910,7911,7912,7933,7934,8250},
    ('height','normal-u000'):{7895,7896,7914,8250},
    ('height','teleport-u024'):{7914,7915,7916,7918,7919,7920,7945,8250},
    ('height','teleport-u048'):{7942,7943,7944,8250},
}
FIELDS=['frame','world','level','mode','task','engine','state','x_page','x','x_sub',
        'speed','force','facing','moving','y','y_high','y_speed','climb_timer',
        'camera_page','camera_x','screen_right_page','area_type','destination',
        'entrance','vine_count','vine_height','saved_pad','player_scroll',
        'scroll_amount','bb_0504','bb_0574','bb_0584','bb_0594','bb_05a4','bb_05b4']


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def rows(path):
    with path.open(newline='') as source:
        return list(csv.DictReader(source))


def csv_text(data):
    stream=io.StringIO(newline='')
    writer=csv.DictWriter(stream,fieldnames=list(data[0]),lineterminator='\n')
    writer.writeheader();writer.writerows(data)
    return stream.getvalue()


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('--write',action='store_true',help='create evidence once; refuse replacements')
    args=parser.parse_args()
    screening,checkpoints,runs=[],[],[]
    unique=set();trace_by_family={};all_hashes={}
    for family,expected in FAMILIES.items():
        directory=LOCAL/(family+'-001');config_path=LOCAL/(family+'.json')
        manifest=json.loads((directory/'run.json').read_text())
        config=json.loads(config_path.read_text())
        assert manifest['status']=='complete'
        assert manifest['explicit_trials']==len(config['trials'])==expected
        assert manifest['automatic_controls']==2
        assert manifest['hashes']['config']==sha(config_path)
        assert manifest['hashes']['movie']==sha(Path(manifest['movie']))
        assert manifest['results_sha256']==sha(directory/'results.csv')
        assert manifest['trace_sha256']==sha(directory/'trace.csv')
        assert (directory/'complete.txt').read_text()=='ok\n'
        result={r['id']:r for r in rows(directory/'results.csv')}
        assert result['baseline']['ram_hex']==result['noop']['ram_hex']
        assert len(result)==expected+1
        traces=defaultdict(list)
        for row in rows(directory/'trace.csv'):traces[row['id']].append(row)
        assert set(traces)==set(result)=={'baseline'}|{t['id'] for t in config['trials']}
        hashes={t['id']:sha(directory/'candidates'/(t['id']+'.fm2')) for t in config['trials']}
        assert hashes['noop']==manifest['hashes']['movie']
        unique.update(hashes.values());all_hashes[family]=hashes
        trace_by_family[family]=traces
        for trial,trace in traces.items():
            assert [int(r['frame']) for r in trace]==list(range(manifest['branch_frame']+1,manifest['end_frame']+1))
            pulse=7895+int(trial.split('-u')[-1]) if family=='height' and '-u' in trial else None
            at_pulse=next((r for r in trace if int(r['frame'])==pulse),None)
            land=next((r for r in trace if r['state']=='0' and (pulse is None or int(r['frame'])>=pulse)),None)
            displaced=next((r for r in trace if r['x_page']=='0' and r['x']=='202'),None)
            raw_ram=bytes.fromhex(result[trial]['ram_hex']);assert len(raw_ram)==2048
            row=dict(family=family,id=trial,
                entry_kind='automatic_direct_baseline' if trial=='baseline' else 'explicit',
                movie_sha256=manifest['hashes']['movie'] if trial=='baseline' else hashes[trial],
                first_attach=result[trial]['first_attach'],pulse_frame=pulse if pulse is not None else '',
                pulse_x=at_pulse['x'] if at_pulse else '',pulse_y=at_pulse['y'] if at_pulse else '',
                pulse_state=at_pulse['state'] if at_pulse else '',pulse_facing=at_pulse['facing'] if at_pulse else '',
                first_x202=int(displaced['frame']) if displaced else '',
                first_ground_after_pulse=int(land['frame']) if land else '',
                ground_x=land['x'] if land else '',ground_y=land['y'] if land else '',
                final_frame=trace[-1]['frame'],final_page=trace[-1]['x_page'],final_x=trace[-1]['x'],
                final_y=trace[-1]['y'],final_state=trace[-1]['state'],final_engine=trace[-1]['engine'],
                final_ram_sha256=hashlib.sha256(raw_ram).hexdigest())
            screening.append(row)
            checkpoints.extend(dict(family=family,id=trial,**{k:r[k] for k in FIELDS})
                for r in trace if int(r['frame']) in CHECKPOINTS.get((family,trial),set()))
        runs.append(dict(family=family,local_output=str(directory.relative_to(ROOT)),
                         manifest=manifest,config=config,
                         distinct_explicit_movie_hashes=len(set(hashes.values())),
                         inherited_noop_final_ram_matches_baseline=True))

    expected_pulses={0:(7895,154,7914),8:(7903,147,7924),16:(7911,140,7934)}
    for hold,(pulse,y,land_frame) in expected_pulses.items():
        trace=trace_by_family['height'][f'teleport-u{hold:03d}']
        after=[r for r in trace if int(r['frame'])>=pulse]
        assert int(after[0]['y'])==y and after[0]['facing']=='0'
        assert all(r['x_page']=='0' and r['x']=='202' and r['camera_page']=='0' and r['camera_x']=='0' for r in after)
        assert next(int(r['frame']) for r in after if r['state']=='0')==land_frame
    for hold in range(24,129,8):
        assert not any(r['x']=='202' for r in trace_by_family['height'][f'teleport-u{hold:03d}'])
    for hold in range(0,129,8):
        assert not any(r['x']=='202' for r in trace_by_family['height'][f'normal-u{hold:03d}'])
    higher={int(r['frame']):r for r in trace_by_family['height']['teleport-u024']}
    assert (higher[7914]['y'],higher[7914]['state'])==('136','3')
    assert (higher[7915]['y'],higher[7915]['state'])==('135','2')
    normal=trace_by_family['height']['normal-u000']
    assert all(r['x']=='71' and r['state']=='3' for r in normal)
    a=trace_by_family['arrival']['left-8']
    assert next(int(r['frame']) for r in a if r['state']=='3')==7890
    branch=next(r for r in a if r['frame']=='7894')
    assert (branch['x'],branch['y'],branch['facing'],branch['climb_timer'])==('57','154','1','0')

    fdir=LOCAL/'fceux-durable-001';fmeta=json.loads((fdir/'validation.json').read_text())
    assert fmeta['status']=='complete' and fmeta['hashes']['movie']==all_hashes['height']['teleport-u000']
    assert fmeta['trace_sha256']==sha(fdir/'trace.csv') and fmeta['hooks_sha256']==sha(fdir/'hooks.csv')
    ftrace=rows(fdir/'trace.csv');native={r['frame']:r for r in trace_by_family['height']['teleport-u000']}
    for r in ftrace:
        if r['frame'] in native:
            for key in ['x_page','x','y_high','y','facing','engine','state','camera_page','camera_x']:
                assert r[key]==native[r['frame']][key],(r['frame'],key)
    selected=[];movies={}
    for name,family,trial in SELECTIONS:
        source=LOCAL/(family+'-001')/'candidates'/(trial+'.fm2')
        target=HERE/'candidates'/(name+'.fm2');movies[target]=source.read_bytes()
        selected.append(dict(path=str(target.relative_to(HERE)),source=str(source.relative_to(ROOT)),sha256=sha(source)))
    summary=dict(status='native_complete_with_existing_FCEUX_crosscheck',explicit_entries=41,
        explicit_inherited_noops=2,distinct_explicit_movie_hashes=len(unique),
        automatic_direct_baselines=2,automatic_restoration_repeats=2,
        runs=runs,selected_movies=selected,
        existing_independent_FCEUX=dict(local_output=str(fdir.relative_to(ROOT)),
            validation_sha256=sha(fdir/'validation.json'),movie_sha256=fmeta['hashes']['movie'],
            trace_sha256=fmeta['trace_sha256'],hooks_sha256=fmeta['hooks_sha256'],
            checked='All overlapping player position/state/camera fields match native through8250. Root owns original validation; it was not rewritten.'),
        conclusion='Only Up0/8/16 among17 LR timings produce and preserve X202; initial after-frame relocation57->202 is145 pixels, versus normal Right57->71. All three land on floorY176. Longer tested Up holds lose or reacquire vine attachment and do not produce the teleport.',
        limitations='No platform-top landing, ending condition, downstream speedup or full-run finish established by these41 entries.')
    outputs={HERE/'evidence/screening.csv':csv_text(screening).encode(),
             HERE/'evidence/checkpoints.csv':csv_text(checkpoints).encode(),
             HERE/'evidence/summary.json':(json.dumps(summary,indent=2)+'\n').encode(),**movies}
    if args.write:
        assert not any(p.exists() for p in outputs)
        for p,data in outputs.items():p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(data)
    else:
        for p,data in outputs.items():assert p.read_bytes()==data,p
    print(f'Verified 41 native entries/{len(unique)} distinct movies; three durable placements; existing FCEUX crosscheck passed.')


if __name__=='__main__':main()
